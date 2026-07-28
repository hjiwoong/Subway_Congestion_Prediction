# API 응답 본문 모델
# 서버 → 클라이언트로 돌려주는 데이터 구조 정의

from datetime import datetime, date

from pydantic import BaseModel, ConfigDict, Field


# 공통 기반 클래스
class BaseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# 주차장 단일 조회 응답 모델
class ParkingInfoResponse(BaseResponse):
    id: int
    lot_name: str
    district: str
    capacity: int
    lat: float
    lng: float


# 주차장 목록 + 페이지네이션 응답 모델
class ParkingListResponse(BaseResponse):
    total: int
    page: int
    size: int
    items: list[ParkingInfoResponse]


# 회원가입 성공 응답 모델
class UserSignUpResponse(BaseResponse):
    id: int
    email: str
    name: str
    role: str
    is_active: bool
    created_at: datetime


# =========================
# 지하철 1시간 단위 혼잡도 예측 응답 모델
# =========================
class HourlyPredictionResponse(BaseResponse):
    hour: int = Field(
        ...,
        ge=0,
        le=23,
        description="예측 시간",
    )

    predicted_count: float = Field(
        ...,
        ge=0,
        description="예측 승객 수",
    )

    congestion_level: str = Field(
        ...,
        description="혼잡도 단계",
    )

    congestion_ratio: float = Field(
        ...,
        ge=0,
        description="해당 역·시간 과거 평균 대비 예측 비율",
    )


class SubwayPredictResponse(BaseResponse):
    station_id: int
    station_name: str
    predict_date: date
    model_version: str | None = None
    predictions: list[HourlyPredictionResponse]
