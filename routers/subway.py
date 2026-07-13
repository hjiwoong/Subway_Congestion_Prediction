from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from starlette import status

from database.db_connection import get_session
from models.models import SubwayStation, SubwayHourly


router = APIRouter(tags=["지하철"])


@router.get(
    "/stations",
    status_code=status.HTTP_200_OK,
)
def get_stations_handler(
    session: Session = Depends(get_session),
):
    stmt = (
        select(SubwayStation)
        .order_by(SubwayStation.id)
    )

    stations = (
        session.execute(stmt)
        .scalars()
        .all()
    )

    return stations


@router.get(
    "/stations/{station_id}/hourly",
    status_code=status.HTTP_200_OK,
)
def get_station_hourly_handler(
    station_id: int,
    page: int = Query(default=1, ge=1),
    size: int = Query(default=30, ge=1, le=100),
    session: Session = Depends(get_session),
):
    # 지하철역 존재 여부 확인
    station = session.get(
        SubwayStation,
        station_id,
    )

    if not station:
        raise HTTPException(
            status_code=404,
            detail="지하철역을 찾을 수 없습니다",
        )

    # 페이지 시작 위치 계산
    offset = (page - 1) * size

    # 해당 역의 시간대별 데이터 전체 개수
    total = session.scalar(
        select(
            func.count(SubwayHourly.id)
        )
        .where(
            SubwayHourly.station_id
            == station_id
        )
    )

    # 해당 역의 시간대별 데이터 조회
    stmt = (
        select(SubwayHourly)
        .where(
            SubwayHourly.station_id
            == station_id
        )
        .order_by(
            SubwayHourly.use_date,
            SubwayHourly.hour,
        )
        .offset(offset)
        .limit(size)
    )

    rows = (
        session.execute(stmt)
        .scalars()
        .all()
    )

    return {
        "total": total,
        "page": page,
        "size": size,
        "items": rows,
    }