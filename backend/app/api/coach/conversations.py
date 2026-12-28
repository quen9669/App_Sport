"""Conversations and the coach's answer, streamed.

The answer is streamed with Server-Sent Events (SSE): one HTTP response that
stays open and receives small ``event: ... / data: {...}`` messages as the
coach writes, so the text appears word by word on screen.
"""

import json
import logging
from collections.abc import Iterator
from datetime import datetime
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session, sessionmaker

from app.api.coach.deps import CoachName, get_llm
from app.api.coach.plans import PlanOut
from app.coach.engine import (
    CoachEvent,
    DoneEvent,
    Engine,
    ErrorEvent,
    PlanEvent,
    TextEvent,
    ToolEvent,
)
from app.coach.llm import LLM
from app.coach.plans import plan_data
from app.coach.tools import ALL_TOOLS
from app.config import Settings, get_settings
from app.db.models import CoachConversation
from app.db.session import get_db, provide_session_factory
from app.db.types import utc_now
from app.repositories import coach as coach_repo

logger = logging.getLogger(__name__)

router = APIRouter()

MAX_QUESTION_CHARS = 4000


class ConversationOut(BaseModel):
    id: int
    title: str
    created_at: datetime
    updated_at: datetime


class ShownMessage(BaseModel):
    """A message as the screen shows it: text, the tools the coach used, its plans."""

    role: str  # "user" or "assistant"
    text: str
    tools: list[str]  # French labels, e.g. "lit ton sommeil"
    plans: list[PlanOut] = []


class ConversationDetailOut(ConversationOut):
    messages: list[ShownMessage]


def _conversation_out(conversation: CoachConversation) -> ConversationOut:
    return ConversationOut(
        id=conversation.id,
        title=conversation.title,
        created_at=conversation.created_at,
        updated_at=conversation.updated_at,
    )


def _shown(db: Session, conversation: CoachConversation) -> list[ShownMessage]:
    """Merge the model's messages into what a chat shows.

    Tool results (stored with role "user") are not shown; the tools called
    during an answer are attached to the coach's next text.
    """
    plans = coach_repo.plans_by_id(
        db, [i for m in conversation.messages if m.role == "user" for i in _plan_ids(m.content)]
    )
    shown: list[ShownMessage] = []
    pending_tools: list[str] = []
    pending_plans: list[PlanOut] = []
    for message in conversation.messages:
        text = "".join(b.get("text", "") for b in message.content if b.get("type") == "text")
        if message.role == "assistant":
            for block in message.content:
                if block.get("type") == "tool_use" and block["name"] in ALL_TOOLS:
                    pending_tools.append(ALL_TOOLS[block["name"]].label)
            if text:
                shown.append(
                    ShownMessage(
                        role="assistant", text=text, tools=pending_tools, plans=pending_plans
                    )
                )
                pending_tools, pending_plans = [], []
        else:
            pending_plans += [
                PlanOut.model_validate(plan_data(plans[i]))
                for i in _plan_ids(message.content)
                if i in plans
            ]
            if text:
                shown.append(ShownMessage(role="user", text=text, tools=[]))
    return shown


def _plan_ids(blocks: list[dict[str, Any]]) -> list[int]:
    """Ids of the plans proposed in these tool results (``{"plan_id": 3, ...}``)."""
    ids = []
    for block in blocks:
        if block.get("type") != "tool_result" or block.get("is_error"):
            continue
        try:
            plan_id = json.loads(block.get("content") or "{}").get("plan_id")
        except (json.JSONDecodeError, AttributeError):
            continue
        if isinstance(plan_id, int):
            ids.append(plan_id)
    return ids


def _get(db: Session, conversation_id: int) -> CoachConversation:
    conversation = coach_repo.get_conversation(db, conversation_id)
    if conversation is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Conversation not found")
    return conversation


@router.get("/{coach}/conversations", response_model=list[ConversationOut])
def list_conversations(coach: CoachName, db: Session = Depends(get_db)) -> list[ConversationOut]:
    return [_conversation_out(c) for c in coach_repo.list_conversations(db, coach)]


@router.post(
    "/{coach}/conversations",
    response_model=ConversationDetailOut,
    status_code=status.HTTP_201_CREATED,
)
def create_conversation(coach: CoachName, db: Session = Depends(get_db)) -> ConversationDetailOut:
    conversation = coach_repo.create_conversation(db, coach)
    db.commit()
    return ConversationDetailOut(**_conversation_out(conversation).model_dump(), messages=[])


@router.get("/conversations/{conversation_id}", response_model=ConversationDetailOut)
def read_conversation(conversation_id: int, db: Session = Depends(get_db)) -> ConversationDetailOut:
    conversation = _get(db, conversation_id)
    return ConversationDetailOut(
        **_conversation_out(conversation).model_dump(), messages=_shown(db, conversation)
    )


@router.delete("/conversations/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_conversation(conversation_id: int, db: Session = Depends(get_db)) -> None:
    coach_repo.delete_conversation(db, _get(db, conversation_id))
    db.commit()


class QuestionIn(BaseModel):
    text: Annotated[str, Field(min_length=1, max_length=MAX_QUESTION_CHARS)]


def _sse(event: CoachEvent) -> str:
    """One Server-Sent Event: ``event: <name>`` and a JSON ``data`` line."""
    data: dict[str, Any]
    if isinstance(event, TextEvent):
        name, data = "text", {"text": event.text}
    elif isinstance(event, ToolEvent):
        name, data = "tool", {"name": event.name, "label": event.label}
    elif isinstance(event, PlanEvent):
        name, data = "plan", event.plan
    elif isinstance(event, DoneEvent):
        name, data = "done", vars(event)
    else:
        name, data = "error", {"message": event.message}
    return f"event: {name}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


@router.post("/conversations/{conversation_id}/messages")
def ask(
    conversation_id: int,
    payload: QuestionIn,
    factory: sessionmaker[Session] = Depends(provide_session_factory),
    settings: Settings = Depends(get_settings),
    llm: LLM | None = Depends(get_llm),
) -> StreamingResponse:
    with factory() as db:
        _get(db, conversation_id)  # 404 before the stream starts

    def events() -> Iterator[str]:
        # The stream outlives the request handler: it opens its own session.
        with factory() as db:
            if llm is None:
                message = "Le coach attend ta clé API : ajoute GEMINI_API_KEY dans .env."
                yield _sse(ErrorEvent(message))
                return
            conversation = _get(db, conversation_id)
            engine = Engine(db, settings, llm, utc_now())
            try:
                for event in engine.answer(conversation, payload.text.strip()):
                    yield _sse(event)
            except Exception:
                # A bug or a locked database must not leave the screen waiting forever:
                # log it (type and traceback, no data) and tell the screen.
                logger.exception("Coach answer failed (conversation %s)", conversation_id)
                yield _sse(ErrorEvent("Le coach a rencontré une erreur, réessaie."))

    return StreamingResponse(
        events(),
        media_type="text/event-stream",
        # No caching or buffering by a proxy: each event must arrive at once.
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
