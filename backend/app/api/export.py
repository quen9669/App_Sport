"""CSV export routes: what can be exported, and the ZIP download."""

from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.config import Settings, get_settings
from app.db.session import get_db
from app.services import export as export_service
from app.services.export import CATEGORIES, ExportOptions

router = APIRouter(prefix="/export", tags=["export"])


class CategoryOut(BaseModel):
    key: str
    label: str
    group: str
    default: bool


@router.get("/categories", response_model=list[CategoryOut])
def list_categories() -> list[CategoryOut]:
    return [
        CategoryOut(key=c.key, label=c.label, group=c.group, default=c.default) for c in CATEGORIES
    ]


@router.get("/csv")
def download_csv(
    db: Annotated[Session, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
    categories: Annotated[list[str], Query(min_length=1)],
    anonymise: bool = True,
    since: date | None = None,
) -> Response:
    """A ZIP with one CSV per chosen category (GET: the browser simply downloads it)."""
    unknown = set(categories) - export_service.BY_KEY.keys()
    if unknown:
        raise HTTPException(422, f"Catégorie inconnue : {', '.join(sorted(unknown))}")
    data = export_service.build_zip(
        db, ExportOptions(set(categories), anonymise, since), settings.app_timezone
    )
    return Response(
        data,
        media_type="application/zip",
        headers={"Content-Disposition": 'attachment; filename="app-sport-export.zip"'},
    )
