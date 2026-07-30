# API 요청 본문 검증 모델
# 클라이언트 → 서버로 보내는 데이터 구조 정의

import re
from datetime import date, datetime

from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    field_validator,
)


# =========================
# 회원가입 요청 모델
# =========================
class UserSignUpRequest(BaseModel):
    email: EmailStr = Field(
        ...,
        description="사용자 이메일 주소",
    )

    password: str = Field(
        ...,
        min_length=8,
        max_length=100,
        description="비밀번호(대문자·소문자·숫자·특수문자 포함)",
    )

    name: str = Field(
        ...,
        min_length=1,
        max_length=50,
        description="이름",
    )

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("이름을 입력해 주세요.")

        return value

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        if not re.search(r"[A-Z]", value):
            raise ValueError(
                "비밀번호에는 대문자가 최소 1개 포함되어야 합니다."
            )

        if not re.search(r"[a-z]", value):
            raise ValueError(
                "비밀번호에는 소문자가 최소 1개 포함되어야 합니다."
            )

        if not re.search(r"[0-9]", value):
            raise ValueError(
                "비밀번호에는 숫자가 최소 1개 포함되어야 합니다."
            )

        if not re.search(r"[^A-Za-z0-9]", value):
            raise ValueError(
                "비밀번호에는 특수문자가 최소 1개 포함되어야 합니다."
            )

        return value


# =========================
# 로그인 요청 모델
# =========================
class UserLoginRequest(BaseModel):
    email: EmailStr = Field(
        ...,
        description="사용자 이메일 주소",
    )

    password: str = Field(
        ...,
        min_length=8,
        max_length=100,
        description="비밀번호(평문 입력)",
    )


# =========================
# 지하철 1시간 단위 혼잡도 예측 요청 모델
# =========================
class SubwayPredictRequest(BaseModel):
    station_id: int = Field(
        ...,
        gt=0,
        description="지하철역 ID",
    )

    predict_date: date = Field(
        ...,
        description="예측 날짜",
    )

# =========================
# 관심 역 등록 요청 모델
# =========================
class FavoriteStationCreateRequest(BaseModel):
    station_name: str = Field(
        ...,
        min_length=1,
        max_length=60,
        description="관심 역 이름",
    )


# =========================
# 회원 건의사항 요청 모델
# =========================
class SuggestionCreateRequest(BaseModel):
    station_name: str = Field(..., min_length=1, max_length=60)
    suggestion_time: int = Field(
        ...,
        ge=6,
        le=23,
        description="관련 시간(6시~23시)",
    )
    content: str = Field(..., min_length=1, max_length=1000)


class PredictionHistoryCreateRequest(BaseModel):
    station_id: int = Field(..., gt=0)
    predict_date: date
    hour: int = Field(..., ge=6, le=23)
    predicted_count: float = Field(..., ge=0)
    congestion_level: str = Field(..., min_length=1, max_length=20)
    congestion_ratio: float = Field(default=0, ge=0)
    model_version: str | None = Field(default=None, max_length=50)

# =========================
# 관리자 요청 모델
# =========================
class UserRoleUpdateRequest(BaseModel):
    role: str = Field(..., pattern="^(user|admin)$")

class UserStatusUpdateRequest(BaseModel):
    is_active: bool

class EventCreateRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    station: str = Field(..., min_length=1, max_length=60)
    start_date: datetime
    end_date: datetime
    type: str = Field(..., min_length=1, max_length=30)

class SuggestionStatusUpdateRequest(BaseModel):
    status: str = Field(..., pattern="^(처리전|처리중|처리완료)$")
