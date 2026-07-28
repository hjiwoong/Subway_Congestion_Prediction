from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
)
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from auth.jwt import decode_access_token
from database.db_connection import get_session
from models.models import Suggestion, SubwayStation, User


router = APIRouter(
    prefix="/suggestions",
    tags=["건의사항"],
)

# Authorization: Bearer 토큰 추출
bearer_scheme = HTTPBearer(auto_error=False)


class SuggestionCreateRequest(BaseModel):
    station_name: str = Field(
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
        min_length=1,
        max_length=1000,
        description="건의 내용",
    )


def get_token_payload(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(bearer_scheme),
    ],
) -> dict:
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="로그인이 필요합니다.",
        )

    return decode_access_token(credentials.credentials)


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
)
def create_suggestion(
    body: SuggestionCreateRequest,
    token_payload: dict = Depends(get_token_payload),
    session: Session = Depends(get_session),
):
    # JWT에서 로그인 사용자 ID 추출
    user_id = token_payload.get("user_id")

    user = session.get(User, user_id)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="사용자 정보를 찾을 수 없습니다.",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="비활성화된 계정입니다.",
        )

    # 프론트에서 받은 역 이름으로 DB 역 조회
    station = session.scalar(
        select(SubwayStation).where(
            SubwayStation.station_name == body.station_name
        )
    )

    if station is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="선택한 지하철역을 찾을 수 없습니다.",
        )

    content = body.content.strip()

    # 현재 Suggestion 테이블에 시간 컬럼이 없어서
    # 입력한 시간을 건의 내용 앞에 합쳐서 저장
    if body.suggestion_time:
        content = f"[관련 시간: {body.suggestion_time.strip()}] {content}"

    suggestion = Suggestion(
        user_id=user.id,
        station_id=station.id,
        content=content,
        status="처리중",
    )

    session.add(suggestion)
    session.commit()
    session.refresh(suggestion)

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
@router.get("/me")
def get_my_suggestions(
    token_payload: dict = Depends(get_token_payload),
    session: Session = Depends(get_session),
):
    user_id = token_payload.get("user_id")

    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="로그인이 필요합니다.",
        )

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
        .where(Suggestion.user_id == user_id)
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