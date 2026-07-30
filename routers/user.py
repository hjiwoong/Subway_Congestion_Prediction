# 회원 관련 API

import logging
import time
from datetime import datetime

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from auth.dependencies import get_current_user
from auth.jwt import create_access_token
from auth.password import hash_password, verify_password
from database.db_connection import get_session
from models.models import PredictionHistory, Suggestion, SubwayStation, User
from schemas.request import (
    SuggestionCreateRequest,
    UserLoginRequest,
    UserSignUpRequest,
)
from schemas.response import (
    PredictionHistoryResponse,
    SuggestionResponse,
    UserLoginResponse,
    UserSignUpResponse,
)


logger = logging.getLogger(__name__)

router = APIRouter(tags=["User"])


# 백그라운드 태스크: 회원가입 환영 이메일
def send_welcome_email(email: str) -> None:
    """실제 이메일 연동 전 테스트용 환영 이메일 작업."""
    try:
        time.sleep(5)
        logger.info("Send Welcome Email to %s", email)
    except Exception:
        # 이메일 실패가 회원가입 자체를 실패시키면 안 되므로 로그만 남긴다.
        logger.exception("환영 이메일 처리 중 오류: email=%s", email)


# 회원가입
@router.post(
    "/users/signup",
    status_code=status.HTTP_201_CREATED,
    response_model=UserSignUpResponse,
)
def signup_user_handler(
    body: UserSignUpRequest,
    background_tasks: BackgroundTasks,
    session: Session = Depends(get_session),
):
    """신규 회원을 등록한다."""

    existing_user = session.scalar(
        select(User).where(User.email == body.email)
    )

    if existing_user is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="이미 사용 중인 이메일입니다.",
        )

    user = User(
        email=str(body.email),
        hashed_password=hash_password(body.password),
        name=body.name.strip(),
        role="user",
    )

    try:
        session.add(user)
        session.commit()
        session.refresh(user)

    except IntegrityError as error:
        session.rollback()
        logger.warning(
            "회원가입 제약조건 오류: email=%s",
            body.email,
            exc_info=error,
        )
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="이미 사용 중인 이메일이거나 저장할 수 없는 회원 정보입니다.",
        ) from error

    except SQLAlchemyError as error:
        session.rollback()
        logger.exception(
            "회원가입 DB 오류: email=%s",
            body.email,
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="회원가입 처리 중 오류가 발생했습니다.",
        ) from error

    background_tasks.add_task(send_welcome_email, user.email)

    return user


# 로그인
@router.post(
    "/users/login",
    status_code=status.HTTP_200_OK,
    response_model=UserLoginResponse,
)
def login_user_handler(
    body: UserLoginRequest,
    session: Session = Depends(get_session),
):
    """이메일과 비밀번호를 검증하고 JWT를 발급한다."""

    try:
        user = session.scalar(
            select(User).where(User.email == body.email)
        )

    except SQLAlchemyError as error:
        logger.exception(
            "로그인 사용자 조회 DB 오류: email=%s",
            body.email,
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="로그인 처리 중 오류가 발생했습니다.",
        ) from error

    if user is None or not verify_password(
        body.password,
        user.hashed_password,
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="이메일 또는 비밀번호가 올바르지 않습니다.",
        )

    if not getattr(user, "is_active", True):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="비활성화된 계정입니다.",
        )

    user.last_login_at = datetime.now()
    session.commit()

    access_token = create_access_token(
        user_id=user.id,
        role=user.role,
        expires_minutes=60,
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "name": user.name,
        "email": user.email,
        "role": user.role,
    }


# =========================
# 회원 건의사항
# =========================
def _station_name_candidates(station_name: str) -> set[str]:
    cleaned = station_name.strip()
    candidates = {cleaned}
    if cleaned.endswith("역"):
        candidates.add(cleaned[:-1])
    else:
        candidates.add(f"{cleaned}역")
    return candidates


@router.post(
    "/suggestions",
    status_code=status.HTTP_201_CREATED,
    response_model=SuggestionResponse,
)
def create_suggestion_handler(
    body: SuggestionCreateRequest,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    """로그인한 회원의 건의사항을 DB에 등록한다."""
    station = session.scalar(
        select(SubwayStation).where(
            SubwayStation.station_name.in_(
                _station_name_candidates(body.station_name)
            )
        )
    )

    if station is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="선택한 지하철역을 찾을 수 없습니다.",
        )

    suggestion = Suggestion(
        user_id=current_user.id,
        station_id=station.id,
        content=body.content.strip(),
        suggestion_time=body.suggestion_time,
        status="처리전",
    )

    try:
        session.add(suggestion)
        session.commit()
        session.refresh(suggestion)
    except SQLAlchemyError as error:
        session.rollback()
        logger.exception("건의사항 등록 DB 오류: user_id=%s", current_user.id)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="건의사항 등록 중 오류가 발생했습니다.",
        ) from error

    return {
        "id": suggestion.id,
        "station_id": station.id,
        "station_name": station.station_name,
        "suggestion_time": suggestion.suggestion_time,
        "content": suggestion.content,
        "status": suggestion.status,
        "created_at": suggestion.created_at,
    }


@router.get(
    "/suggestions/me",
    response_model=list[SuggestionResponse],
)
def get_my_suggestions_handler(
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    """현재 로그인한 회원이 작성한 건의사항을 최신순으로 반환한다."""
    rows = session.execute(
        select(Suggestion, SubwayStation.station_name)
        .join(
            SubwayStation,
            SubwayStation.id == Suggestion.station_id,
        )
        .where(Suggestion.user_id == current_user.id)
        .order_by(Suggestion.created_at.desc(), Suggestion.id.desc())
    ).all()

    return [
        {
            "id": suggestion.id,
            "station_id": suggestion.station_id,
            "station_name": station_name,
            "suggestion_time": suggestion.suggestion_time,
            "content": suggestion.content,
            "status": suggestion.status,
            "created_at": suggestion.created_at,
        }
        for suggestion, station_name in rows
    ]


# =========================
# 사용자 예측 기록
# =========================
@router.get(
    "/prediction-history/me",
    response_model=list[PredictionHistoryResponse],
)
def get_my_prediction_history_handler(
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    rows = session.execute(
        select(PredictionHistory, SubwayStation.station_name)
        .join(SubwayStation, SubwayStation.id == PredictionHistory.station_id)
        .where(PredictionHistory.user_id == current_user.id)
        .order_by(PredictionHistory.created_at.desc(), PredictionHistory.id.desc())
        .limit(100)
    ).all()

    return [
        {
            "id": history.id,
            "station_id": history.station_id,
            "station_name": station_name,
            "predict_date": history.predict_date,
            "hour": history.hour,
            "predicted_count": history.predicted_count,
            "congestion_level": history.congestion_level,
            "congestion_ratio": history.congestion_ratio,
            "model_version": history.model_version,
            "created_at": history.created_at,
        }
        for history, station_name in rows
    ]


@router.delete(
    "/prediction-history/{history_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_prediction_history_handler(
    history_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    history = session.scalar(
        select(PredictionHistory).where(
            PredictionHistory.id == history_id,
            PredictionHistory.user_id == current_user.id,
        )
    )
    if history is None:
        raise HTTPException(status_code=404, detail="예측 기록을 찾을 수 없습니다.")
    session.delete(history)
    session.commit()
    return None


@router.delete(
    "/prediction-history/me/all",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_all_prediction_history_handler(
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    session.execute(
        delete(PredictionHistory).where(
            PredictionHistory.user_id == current_user.id
        )
    )
    session.commit()
    return None
