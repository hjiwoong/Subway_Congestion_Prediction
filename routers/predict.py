from datetime import date

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import extract, func, select
from sqlalchemy.orm import Session

from database.db_connection import get_session
from models.models import SubwayHourly, SubwayStation


router = APIRouter(
    prefix="/api/predict",
    tags=["혼잡도 예측"],
)


# 프로젝트에서 사용할 주요 10개 역
TARGET_STATIONS = [
    "잠실역",
    "홍대입구역",
    "강남역",
    "구로디지털단지역",
    "신림역",
    "삼성역",
    "성수역",
    "선릉역",
    "을지로입구역",
    "신도림역",
]


class PredictRequest(BaseModel):
    station_id: int = Field(gt=0)
    target_date: date
    hour: int = Field(ge=0, le=23)


class PredictResponse(BaseModel):
    station_id: int
    station_name: str
    target_date: date
    hour: int
    predicted_passengers: int
    congestion_level: str
    congestion_message: str
    calculation_basis: str


def get_congestion_info(passengers: int) -> tuple[str, str]:
    """
    프로젝트 화면 표시용 임시 혼잡도 기준입니다.
    실제 서비스에서는 학습 데이터의 분위수나 역별 수용량 기준으로 교체하는 것이 좋습니다.
    """
    if passengers < 10_000:
        return "여유", "비교적 여유로운 시간대로 예상됩니다."
    if passengers < 20_000:
        return "보통", "일반적인 수준의 이용객이 예상됩니다."
    if passengers < 35_000:
        return "혼잡", "혼잡할 수 있으니 이동 시간을 여유 있게 잡아주세요."
    return "매우 혼잡", "매우 혼잡할 가능성이 높아 다른 시간대 이용을 권장합니다."


@router.get("/stations")
def get_target_stations(
    session: Session = Depends(get_session),
):
    """
    예측 화면에서 사용할 대상 역 목록을 반환합니다.
    DB의 역 이름이 TARGET_STATIONS와 정확히 일치해야 합니다.
    """
    rows = session.execute(
        select(SubwayStation)
        .where(SubwayStation.station_name.in_(TARGET_STATIONS))
    ).scalars().all()

    by_name = {row.station_name: row for row in rows}

    return [
        {
            "id": by_name[name].id,
            "station_name": by_name[name].station_name,
            "line": by_name[name].line,
        }
        for name in TARGET_STATIONS
        if name in by_name
    ]


@router.post(
    "",
    response_model=PredictResponse,
    status_code=status.HTTP_200_OK,
)
def predict_congestion(
    body: PredictRequest,
    session: Session = Depends(get_session),
):
    """
    1차 기능 구현:
    같은 역·같은 시간·같은 요일의 과거 평균 이용객을 계산합니다.

    실제 ML 모델 연결 시에는 이 평균 계산 부분을
    joblib 모델의 predict() 호출로 교체하면 됩니다.
    """
    station = session.get(SubwayStation, body.station_id)

    if station is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="선택한 지하철역을 찾을 수 없습니다.",
        )

    if station.station_name not in TARGET_STATIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="현재 예측 대상 10개 역만 선택할 수 있습니다.",
        )

    # Python weekday: 월요일=0, 일요일=6
    target_weekday = body.target_date.weekday()

    # MySQL DAYOFWEEK: 일요일=1, 월요일=2, ... 토요일=7
    mysql_day_of_week = ((target_weekday + 1) % 7) + 1

    # 가장 유사한 조건: 같은 역 + 같은 시간 + 같은 요일
    predicted = session.scalar(
        select(func.avg(SubwayHourly.passenger_count))
        .where(
            SubwayHourly.station_id == body.station_id,
            SubwayHourly.hour == body.hour,
            extract("dayofweek", SubwayHourly.use_date) == mysql_day_of_week,
        )
    )
    calculation_basis = "동일 역·동일 시간·동일 요일의 과거 평균"

    # 데이터가 없으면 같은 역 + 같은 시간 평균으로 대체
    if predicted is None:
        predicted = session.scalar(
            select(func.avg(SubwayHourly.passenger_count))
            .where(
                SubwayHourly.station_id == body.station_id,
                SubwayHourly.hour == body.hour,
            )
        )
        calculation_basis = "동일 역·동일 시간의 과거 평균"

    # 그래도 없으면 해당 역 전체 평균으로 대체
    if predicted is None:
        predicted = session.scalar(
            select(func.avg(SubwayHourly.passenger_count))
            .where(SubwayHourly.station_id == body.station_id)
        )
        calculation_basis = "해당 역 전체 과거 평균"

    if predicted is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="해당 역의 예측 기준 데이터가 없습니다.",
        )

    predicted_passengers = max(0, round(float(predicted)))
    congestion_level, congestion_message = get_congestion_info(
        predicted_passengers
    )

    return PredictResponse(
        station_id=station.id,
        station_name=station.station_name,
        target_date=body.target_date,
        hour=body.hour,
        predicted_passengers=predicted_passengers,
        congestion_level=congestion_level,
        congestion_message=congestion_message,
        calculation_basis=calculation_basis,
    )
