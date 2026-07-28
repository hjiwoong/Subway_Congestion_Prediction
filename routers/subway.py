from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from starlette import status

from database.db_connection import get_session
from models.models import SubwayStation, SubwayHourly
from schemas.request import SubwayPredictRequest
from schemas.response import SubwayPredictResponse

# 프로젝트의 실제 경로에 맞게 ml 패키지 경로를 유지한다.
from ml.prediction_data import load_prediction_data
from ml.predictor import (
    load_model_artifact,
    predict_passenger_counts,
)


router = APIRouter(tags=["지하철"])


def get_congestion_level(
    predicted_count: float,
    historical_mean: float,
) -> tuple[str, float]:
    """
    해당 역·시간의 과거 평균 대비 예측 비율로 혼잡도를 계산한다.

    비율 기준은 서비스 표시용 초기 기준이다.
    추후 검증 데이터 분포를 이용해 조정할 수 있다.
    """

    if historical_mean <= 0:
        historical_mean = 1.0

    ratio = predicted_count / historical_mean

    if ratio < 0.80:
        level = "여유"
    elif ratio < 1.05:
        level = "보통"
    elif ratio < 1.30:
        level = "혼잡"
    else:
        level = "매우혼잡"

    return level, round(float(ratio), 3)


def get_station_hour_means(
    artifact: dict,
    station_id: int,
) -> dict[int, float]:
    """pkl의 station_hour 과거 통계에서 시간별 평균을 가져온다."""

    history_df = artifact["history_tables"]["station_hour"]

    station_history = history_df[
        history_df["station_id"] == station_id
    ]

    return {
        int(row["hour"]): float(row["station_hour_mean"])
        for _, row in station_history.iterrows()
    }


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
    station = session.get(
        SubwayStation,
        station_id,
    )

    if not station:
        raise HTTPException(
            status_code=404,
            detail="지하철역을 찾을 수 없습니다",
        )

    offset = (page - 1) * size

    total = session.scalar(
        select(
            func.count(SubwayHourly.id)
        )
        .where(
            SubwayHourly.station_id
            == station_id
        )
    )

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


@router.post(
    "/subway/predict",
    status_code=status.HTTP_200_OK,
    response_model=SubwayPredictResponse,
)
def predict_subway_congestion_handler(
    body: SubwayPredictRequest,
    session: Session = Depends(get_session),
):
    """
    선택한 역과 날짜에 대해 06시~23시의
    1시간 단위 승객 수와 혼잡도를 예측한다.
    """

    try:
        prediction_df = load_prediction_data(
            session=session,
            station_id=body.station_id,
            predict_date=body.predict_date,
        )

        predictions = predict_passenger_counts(
            prediction_df
        )

        artifact = load_model_artifact()

    except LookupError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error

    except (ValueError, KeyError, TypeError) as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(error),
        ) from error

    except RuntimeError as error:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(error),
        ) from error

    except Exception as error:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="지하철 혼잡도 예측 중 오류가 발생했습니다.",
        ) from error

    if len(predictions) != len(prediction_df):
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="예측 결과 개수가 시간별 입력 행 개수와 다릅니다.",
        )

    station_hour_means = get_station_hour_means(
        artifact=artifact,
        station_id=body.station_id,
    )

    fallback_mean = float(
        artifact["history_fallback_value"]
    )

    hourly_results = []

    for hour, predicted_count in zip(
        prediction_df["hour"].tolist(),
        predictions,
    ):
        predicted_value = round(
            max(float(predicted_count), 0.0),
            2,
        )

        historical_mean = station_hour_means.get(
            int(hour),
            fallback_mean,
        )

        congestion_level, congestion_ratio = (
            get_congestion_level(
                predicted_count=predicted_value,
                historical_mean=historical_mean,
            )
        )

        hourly_results.append(
            {
                "hour": int(hour),
                "predicted_count": predicted_value,
                "congestion_level": congestion_level,
                "congestion_ratio": congestion_ratio,
            }
        )

    return {
        "station_id": body.station_id,
        "station_name": str(
            prediction_df.iloc[0]["station_name"]
        ),
        "predict_date": body.predict_date,
        "model_version": artifact.get("version"),
        "predictions": hourly_results,
    }
