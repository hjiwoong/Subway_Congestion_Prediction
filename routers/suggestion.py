# 건의사항 관련 API

import logging

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from auth.dependencies import get_current_user
from database.db_connection import get_session
from models.models import Suggestion, SubwayStation, User


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/suggestions",
    tags=["건의사항"],
)


class SuggestionCreateRequest(BaseModel):
    station_name: str = Field(
        ...,
        min_length=1,
        max_length=60,
        description="건의 대상 지하철역",
    )

    suggestion_time: str | None = Field(
        default=None,
        max_length=50,
        description="관련 시간",
    )

    content: str = Field(
        ...,
        min_length=1,
        max_length=1000,
        description="건의 내용",
    )


# =========================
# 건의사항 등록
# POST /suggestions
# =========================
@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
)
def create_suggestion(
    body: SuggestionCreateRequest,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    """현재 로그인한 사용자의 건의사항을 등록한다."""

    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="비활성화된 계정입니다.",
        )

    station_name = body.station_name.strip()
    content = body.content.strip()

    if not station_name:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="지하철역을 선택해 주세요.",
        )

    if not content:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="건의 내용을 입력해 주세요.",
        )

    station = session.scalar(
        select(SubwayStation).where(
            SubwayStation.station_name == station_name
        )
    )

    if station is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="선택한 지하철역을 찾을 수 없습니다.",
        )

    if body.suggestion_time:
        suggestion_time = body.suggestion_time.strip()

        if suggestion_time:
            content = f"[관련 시간: {suggestion_time}] {content}"

    suggestion = Suggestion(
        user_id=current_user.id,
        station_id=station.id,
        content=content,
        status="처리전",
    )

    try:
        session.add(suggestion)
        session.commit()
        session.refresh(suggestion)

    except SQLAlchemyError as error:
        session.rollback()
        logger.exception(
            "건의사항 등록 DB 오류: user_id=%s, station_id=%s",
            current_user.id,
            station.id,
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="건의사항 등록 중 오류가 발생했습니다.",
        ) from error

    return {
        "id": suggestion.id,
        "user_id": suggestion.user_id,
        "station_id": suggestion.station_id,
        "station_name": station.station_name,
        "content": suggestion.content,
        "status": suggestion.status,
        "created_at": suggestion.created_at,
        "message": "건의사항이 등록되었습니다.",
    }


# =========================
# 내 건의사항 목록 조회
# GET /suggestions/me
# =========================
@router.get("/me")
def get_my_suggestions(
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    """현재 로그인한 사용자의 건의사항 목록을 조회한다."""

    rows = session.execute(
        select(
            Suggestion.id,
            Suggestion.content,
            Suggestion.status,
            Suggestion.created_at,
            SubwayStation.station_name,
        )
        .join(
            SubwayStation,
            Suggestion.station_id == SubwayStation.id,
        )
        .where(Suggestion.user_id == current_user.id)
        .order_by(Suggestion.created_at.desc())
    ).all()

    return [
        {
            "id": row.id,
            "station_name": row.station_name,
            "content": row.content,
            "status": row.status,
            "created_at": row.created_at,
        }
        for row in rows
    ]
