# 회원 관련 API

import logging
import time

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from auth.jwt import create_access_token
from auth.password import hash_password, verify_password
from database.db_connection import get_session
from models.models import User
from schemas.request import UserLoginRequest, UserSignUpRequest
from schemas.response import UserLoginResponse, UserSignUpResponse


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
