# ✅ 반드시 모델 임포트 후 create_all() 실행
import os
import joblib
from pathlib import Path
from contextlib import asynccontextmanager # 파이썬 비동기 컨텍스트 매니저 애플리케이션 시작과 종료 시점에 실행할 코드를 정의

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware
from fastapi.templating import Jinja2Templates

from fastapi import Request
from fastapi.responses import HTMLResponse

# DB 엔진과 ORM Base 클래스
from database.db_connection import engine
from database.orm import Base

# from models.models import ParkingInfo, ParkingDaily, Holiday, User, Reservation
import models.models

# 라우터 임포트
from routers.user   import router as user_router
from routers.subway import router as subway_router
from routers.admin import router as admin_router
from routers.predict import router as predict_router
from routers.suggestion import router as suggestion_router
# from routers.reservation import router as reservation_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 서버 시작 시 실행
    Base.metadata.create_all(bind=engine) # 테이블 생성 지지: 이미 존재하는 테이블은 건너뛰고 없는 테이블만 생성
    print("DB 테이블 자동 생성 완료")
    #ML 모델 로드

    yield # yield를 기준으로 시작/종료 코드를 나눈다
    # 서버 종료 시 실행
    print("서버 종료")

# FastAPI 앱 생성
app = FastAPI(
    title="서울 지하철 혼잡도 예측 API",
    version= "1.0.0",
    lifespan= lifespan, # 없으면 테이블 생성 안됨, #lifespan - 서버시작/종료 처리
)

# 라우터 등록
app.include_router(subway_router) # 지하철 CRUD
app.include_router(user_router) # 회원가입, 로그인
app.include_router(admin_router) # 관리자 대시보드
app.include_router(predict_router) # 혼잡도 기능 구현
app.include_router(suggestion_router) # 건의사항
# app.include_router(reservation_router)

# 미들웨어 등록
# 세션 미들웨어: 요청 처리 과정에서 세션을 생성하고 쿠키를 통해 세션을 유지
# 서버만 말고 있는 secret_key로 세션 쿠키를 서명하고 검증
# pip install itsdangerous <- 쿠키에 저장되는 세션 데이터를 서명하는 라이브러리
app.add_middleware(
    SessionMiddleware,
    secret_key=os.getenv("SECRET_KEY", "hangang-session-secret"),
)

# 점적 파일 서빙 - static/ 폴더의 HTML/CSS/JS 파일을 앱에서 접근 가능하게 제공
# http://127.0.0.1:8000/static/index.html
app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")

@app.get("/admin", response_class=HTMLResponse)
def admin(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="admin.html",
        context={}
    )

@app.get("/predict", response_class=HTMLResponse)
def predict(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="predict.html",
        context={},
    )


@app.get("/mypage", response_class=HTMLResponse)
def mypage(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="mypage.html",
        context={},
    )

# 기본 앤드포인트
@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={}
    )

@app.get("/health", tags=["기본"])
def health():
    """헬스 체크 - Railway 배포 플랫폼이 서버 상태 확인 시 사용"""
    return {"status": "ok"}

# 직접 실행 시 uvicorn 서버 시작
# python main.py 로 실행할 때만 동장
if __name__ == "__main__":
    import os
    import  uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)

