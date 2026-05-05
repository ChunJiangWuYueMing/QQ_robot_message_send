from __future__ import annotations

from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.parse import ParseImageResponse, ParseTextRequest, ParseTextResponse
from app.services.parser.service import ParserService


router = APIRouter(prefix="/parse")


@router.post("/text", response_model=ParseTextResponse)
def parse_text(payload: ParseTextRequest, db: Session = Depends(get_db)) -> ParseTextResponse:
    return ParserService(db).parse_text(payload)


@router.post("/image", response_model=ParseImageResponse)
async def parse_image(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
) -> ParseImageResponse:
    return await ParserService(db).parse_image(file)
