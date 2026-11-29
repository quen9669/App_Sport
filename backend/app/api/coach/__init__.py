"""Coach routes: status and budget, conversations, the streamed answer, plans, memories."""

from fastapi import APIRouter

from app.api.coach import budget, conversations, memories, plans
from app.api.coach.deps import get_llm
from app.api.coach.plans import PlanOut

router = APIRouter(prefix="/coach", tags=["coach"])
# The order is the order the paths are tried: keep it.
for part in (budget, conversations, plans, memories):
    router.include_router(part.router)

__all__ = ["PlanOut", "get_llm", "router"]
