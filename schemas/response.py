# API 응답 본문 모델
# 서버 → 클라이언트로 돌려주는 데이터 구조 정의

from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


class BaseResponse(BaseModel):
    """SQLAlchemy ORM 객체를 응답 모델로 변환할 수 있는 공통 설정."""

    model_config = ConfigDict(from_attributes=True)


# =========================
# 공통 응답 모델
# =========================
class MessageResponse(BaseResponse):
    message: str


class CreatedResponse(MessageResponse):
    id: int


# =========================
# 회원 응답 모델
# =========================
class UserSignUpResponse(BaseResponse):
    id: int
    email: str
    name: str
    role: str
    is_active: bool = True
    created_at: datetime


class UserLoginResponse(BaseResponse):
    access_token: str
    token_type: str = "bearer"
    name: str
    email: str
    role: str


# =========================
# 지하철 예측 응답 모델
# =========================
class HourlyPredictionResponse(BaseResponse):
    hour: int = Field(..., ge=0, le=23, description="예측 시간")
    predicted_count: float = Field(..., ge=0, description="예측 승객 수")
    congestion_level: str = Field(..., description="혼잡도 단계")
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


# =========================
# 관심 역 응답 모델
# =========================
class FavoriteStationResponse(BaseResponse):
    id: int
    station_id: int
    station_name: str
    created_at: datetime



# =========================
# 회원 건의사항 응답 모델
# =========================
class SuggestionResponse(BaseResponse):
    id: int
    station_id: int
    station_name: str
    suggestion_time: int | None = None
    content: str
    status: str
    created_at: datetime

# =========================
# 관리자 통계 응답 모델
# =========================
class AdminStatsSummaryResponse(BaseResponse):
    total_users: int
    week_events: int
    total_suggestions: int


class ModelPerformanceResponse(BaseResponse):
    model_name: str
    best_model_name: str
    version: str
    train_period: str
    test_period: str
    metrics_source: str
    rmsle: float
    rmse: float
    mae: float
    r2: float
    available_models: list[str]


class ChartStatsResponse(BaseResponse):
    period_start: date | None = None
    period_end: date | None = None
    labels: list[str]
    values: list[float]


class StationIssueResponse(BaseResponse):
    station: str
    event_count: int
    suggestion_count: int
    pending_count: int
    has_issue: bool


class StationIssueListResponse(BaseResponse):
    items: list[StationIssueResponse]


# =========================
# 관리자 회원 응답 모델
# =========================
class AdminUserResponse(BaseResponse):
    id: int
    email: str
    name: str
    created_at: datetime
    last_login_at: datetime | None = None
    role: str
    is_active: bool = True


class AdminUserListResponse(BaseResponse):
    total: int
    page: int
    size: int
    items: list[AdminUserResponse]


class UserRoleUpdateResponse(MessageResponse):
    id: int
    role: str


class UserStatusUpdateResponse(MessageResponse):
    id: int
    is_active: bool


# =========================
# 관리자 이벤트 응답 모델
# =========================
class AdminEventResponse(BaseResponse):
    id: int
    title: str
    station_name: str
    event_type: str
    start_date: date | datetime
    end_date: date | datetime


class AdminEventListResponse(BaseResponse):
    total: int
    page: int
    size: int
    items: list[AdminEventResponse]


# =========================
# 관리자 건의사항 응답 모델
# =========================
class AdminSuggestionResponse(BaseResponse):
    id: int
    member_name: str
    station: str
    created_at: datetime
    content: str
    suggestion_time: int | None = None
    status: str


class AdminSuggestionListResponse(BaseResponse):
    total: int
    page: int
    size: int
    items: list[AdminSuggestionResponse]


class SuggestionStatusUpdateResponse(MessageResponse):
    id: int
    status: str


# =========================
# 사용자 예측 기록 응답 모델
# =========================
class PredictionHistoryResponse(BaseResponse):
    id: int
    station_id: int
    station_name: str
    predict_date: date
    hour: int
    predicted_count: float
    congestion_level: str
    congestion_ratio: float
    model_version: str | None = None
    created_at: datetime
