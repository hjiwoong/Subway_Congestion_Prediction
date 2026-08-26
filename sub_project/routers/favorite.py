# 관심 역 관련 API

import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from auth.dependencies import get_current_user
from database.db_connection import get_session
from models.models import FavoriteStation, SubwayStation, User
from schemas.request import FavoriteStationCreateRequest
from schemas.response import FavoriteStationResponse


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/favorites",
    tags=["관심 역"],
)


# =========================
# 내 관심 역 목록 조회
# GET /favorites
# =========================
@router.get(
    "",
    response_model=list[FavoriteStationResponse],
)
def get_my_favorites(
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    """현재 로그인한 사용자가 등록한 관심 역 목록을 조회한다."""

    rows = session.execute(
        select(
            FavoriteStation.id,
            FavoriteStation.station_id,
            SubwayStation.station_name,
            FavoriteStation.created_at,
        )
        .join(
            SubwayStation,
            FavoriteStation.station_id == SubwayStation.id,
        )
        .where(FavoriteStation.user_id == current_user.id)
        .order_by(FavoriteStation.created_at.desc())
    ).all()

    return [
        {
            "id": row.id,
            "station_id": row.station_id,
            "station_name": row.station_name,
            "created_at": row.created_at,
        }
        for row in rows
    ]


# =========================
# 관심 역 등록
# POST /favorites
# =========================
@router.post(
    "",
    response_model=FavoriteStationResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_favorite(
    body: FavoriteStationCreateRequest,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    """현재 로그인한 사용자의 관심 역을 등록한다."""

    station_name = body.station_name.strip()

    if not station_name:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="역 이름을 입력해 주세요.",
        )

    station = session.scalar(
        select(SubwayStation).where(
            SubwayStation.station_name == station_name
        )
    )

    if station is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="존재하지 않는 역입니다.",
        )

    duplicate = session.scalar(
        select(FavoriteStation).where(
            FavoriteStation.user_id == current_user.id,
            FavoriteStation.station_id == station.id,
        )
    )

    if duplicate is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="이미 등록된 관심 역입니다.",
        )

    favorite = FavoriteStation(
        user_id=current_user.id,
        station_id=station.id,
    )

    try:
        session.add(favorite)
        session.commit()
        session.refresh(favorite)

    except IntegrityError as error:
        session.rollback()
        logger.warning(
            "관심 역 제약조건 오류: user_id=%s, station_id=%s",
            current_user.id,
            station.id,
            exc_info=error,
        )
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="이미 등록된 관심 역이거나 저장할 수 없는 데이터입니다.",
        ) from error

    except SQLAlchemyError as error:
        session.rollback()
        logger.exception(
            "관심 역 등록 DB 오류: user_id=%s, station_id=%s",
            current_user.id,
            station.id,
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="관심 역 등록 중 오류가 발생했습니다.",
        ) from error

    return {
        "id": favorite.id,
        "station_id": station.id,
        "station_name": station.station_name,
        "created_at": favorite.created_at,
    }


# =========================
# 관심 역 삭제
# DELETE /favorites/{favorite_id}
# =========================
@router.delete(
    "/{favorite_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_favorite(
    favorite_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    """현재 로그인한 사용자의 관심 역을 삭제한다."""

    favorite = session.scalar(
        select(FavoriteStation).where(
            FavoriteStation.id == favorite_id,
            FavoriteStation.user_id == current_user.id,
        )
    )

    if favorite is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="관심 역을 찾을 수 없습니다.",
        )

    try:
        session.delete(favorite)
        session.commit()

    except SQLAlchemyError as error:
        session.rollback()
        logger.exception(
            "관심 역 삭제 DB 오류: favorite_id=%s, user_id=%s",
            favorite_id,
            current_user.id,
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="관심 역 삭제 중 오류가 발생했습니다.",
        ) from error

    return None
