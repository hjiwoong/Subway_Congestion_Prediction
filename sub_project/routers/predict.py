from datetime import date

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from database.db_connection import get_session
from ml.prediction_data import load_prediction_data
from ml.predictor import get_model_info, predict_passenger_counts
from models.models import PredictionHistory, SubwayStation, User
from auth.jwt import decode_access_token

security = HTTPBearer(auto_error=False)


router = APIRouter(
    prefix="/api/predict",
    tags=["혼잡도 예측"],
)


# 혼잡도 예측 화면에서 사용할 주요 10개 역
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


# =========================================================
# 요청 및 응답 스키마
# =========================================================

class PredictRequest(BaseModel):
    station_id: int = Field(..., gt=0)
    target_date: date
    hour: int = Field(..., ge=6, le=23)


class PredictResponse(BaseModel):
    station_id: int
    station_name: str
    target_date: date
    hour: int
    predicted_passengers: int
    congestion_level: str
    congestion_message: str
    calculation_basis: str



# =========================================================
# 로그인 사용자 확인
# =========================================================

def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
    session: Session = Depends(get_session),
) -> User:
    """기존 auth.jwt 모듈로 현재 로그인 사용자를 조회합니다."""

    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="로그인이 필요한 기능입니다.",
        )

    payload = decode_access_token(credentials.credentials)
    user_id = payload["user_id"]

    user = session.get(User, user_id)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="사용자 정보를 찾을 수 없습니다.",
        )

    if not getattr(user, "is_active", True):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="비활성화된 계정입니다.",
        )

    return user


# =========================================================
# 혼잡도 표시 기준
# =========================================================

def get_congestion_info(
    passengers: int,
) -> tuple[str, str]:
    """
    예측 승객 수를 화면에 표시할 혼잡도 단계로 변환한다.
    """

    if passengers < 4000:
        return (
            "여유",
            "비교적 여유로운 시간대로 예상됩니다.",
        )

    if passengers < 7000:
        return (
            "보통",
            "일반적인 수준의 이용객이 예상됩니다.",
        )

    if passengers < 10000:
        return (
            "혼잡",
            "혼잡할 수 있으니 이동 시간을 여유 있게 잡아주세요.",
        )

    return (
        "매우 혼잡",
        "매우 혼잡할 가능성이 높아 다른 시간대 이용을 권장합니다.",
    )




def calculate_congestion_ratio(passengers: int) -> float:
    """predict.html의 혼잡도 막대와 동일한 기준으로 0~100 값을 계산합니다."""

    if passengers < 4000:
        percent = (passengers / 4000) * 25
    elif passengers < 7000:
        percent = 25 + ((passengers - 4000) / 3000) * 25
    elif passengers < 10000:
        percent = 50 + ((passengers - 7000) / 3000) * 25
    else:
        percent = 75 + min(
            25,
            ((passengers - 10000) / 5000) * 25,
        )

    return round(
        max(0.0, min(100.0, percent)),
        2,
    )


# =========================================================
# 예측 대상 역 목록
# =========================================================

@router.get("/stations")
def get_target_stations(
    session: Session = Depends(get_session),
):
    """
    predict.html의 지하철역 선택창에 표시할 역 목록을 반환한다.
    """

    stations = (
        session.execute(
            select(SubwayStation)
            .where(
                SubwayStation.station_name.in_(
                    TARGET_STATIONS
                )
            )
        )
        .scalars()
        .all()
    )

    stations_by_name = {
        station.station_name: station
        for station in stations
    }

    return [
        {
            "id": stations_by_name[name].id,
            "station_name": stations_by_name[name].station_name,
            "line": stations_by_name[name].line,
        }
        for name in TARGET_STATIONS
        if name in stations_by_name
    ]


# =========================================================
# 단일 시간 혼잡도 예측
# =========================================================

@router.post(
    "",
    response_model=PredictResponse,
    status_code=status.HTTP_200_OK,
)
def predict_congestion(
    body: PredictRequest,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    """
    선택한 역, 날짜, 시간에 대한 승객 수와 혼잡도를 예측한다.

    처리 순서
    1. DB에서 지하철역 확인
    2. prediction_data.py에서 원본 데이터 조회
    3. preprocess.py에서 모델 Feature 생성
    4. predictor.py에서 v10 모델 예측
    """

    # -----------------------------------------------------
    # 1. 역 확인
    # -----------------------------------------------------

    station = session.get(
        SubwayStation,
        body.station_id,
    )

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

    try:
        # -------------------------------------------------
        # 2. DB에서 예측 원본 데이터 조회
        # 선택한 시간 한 개만 조회하므로 DataFrame은 1행이다.
        # -------------------------------------------------

        prediction_data = load_prediction_data(
            session=session,
            station_id=body.station_id,
            predict_date=body.target_date,
            hours=[body.hour],
        )

        # -------------------------------------------------
        # 3. 전처리 후 v10 모델 예측
        # -------------------------------------------------

        predictions = predict_passenger_counts(
            input_df=prediction_data,
        )

        predicted_passengers = max(
            0,
            round(float(predictions[0])),
        )

        # -------------------------------------------------
        # 4. 모델 정보 조회
        # -------------------------------------------------

        model_info = get_model_info()

    except LookupError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error

    except FileNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(error),
        ) from error

    except (
        ValueError,
        TypeError,
        KeyError,
        RuntimeError,
    ) as error:
        print(
            "지하철 혼잡도 예측 오류:",
            repr(error),
        )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"예측 계산 중 오류가 발생했습니다: {error}",
        ) from error

    except Exception as error:
        print(
            "예상하지 못한 혼잡도 예측 오류:",
            repr(error),
        )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="지하철 혼잡도 예측 중 알 수 없는 오류가 발생했습니다.",
        ) from error

    congestion_level, congestion_message = (
        get_congestion_info(
            predicted_passengers,
        )
    )


    # -----------------------------------------------------
    # 5. 예측 결과 DB 저장
    # -----------------------------------------------------

    model_version = str(
        model_info.get("version")
        or model_info.get("model_version")
        or model_info.get("model_name")
        or "-"
    )

    prediction_history = PredictionHistory(
        user_id=current_user.id,
        station_id=station.id,
        predict_date=body.target_date,
        hour=body.hour,
        predicted_count=float(predicted_passengers),
        congestion_level=congestion_level,
        congestion_ratio=calculate_congestion_ratio(
            predicted_passengers,
        ),
        model_version=model_version,
    )

    try:
        session.add(prediction_history)
        session.commit()
    except Exception as error:
        session.rollback()
        print(
            "예측 기록 DB 저장 오류:",
            repr(error),
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="예측 결과를 DB에 저장하는 중 오류가 발생했습니다.",
        ) from error

    return PredictResponse(
        station_id=station.id,
        station_name=station.station_name,
        target_date=body.target_date,
        hour=body.hour,
        predicted_passengers=predicted_passengers,
        congestion_level=congestion_level,
        congestion_message=congestion_message,
        calculation_basis=(
            f"머신러닝 모델({model_info['model_name']}) 예측값"
        ),
    )