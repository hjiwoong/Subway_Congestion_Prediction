# 관리자 대시보드 API
# admin.html에서 호출하는 /admin/* 엔드포인트를 구현합니다.

from __future__ import annotations

from datetime import date, datetime, timedelta
from functools import lru_cache
from pathlib import Path
from typing import Literal

import joblib
import numpy as np
import pandas as pd
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy import and_, delete, extract, func, or_, select
from sqlalchemy.orm import Session

from database.db_connection import get_session
from models.models import (
    Event,
    PredictionHistory,
    SubwayHourly,
    SubwayStation,
    Suggestion,
    User,
)


router = APIRouter(
    prefix="/admin",
    tags=["Admin"],
)


# ---------------------------------------------------------------------
# 요청 Body 스키마
# ---------------------------------------------------------------------
class UserRoleUpdate(BaseModel):
    role: Literal["user", "admin"]


class UserStatusUpdate(BaseModel):
    is_active: bool


class EventCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    station: str = Field(min_length=1, max_length=60)
    start_date: datetime
    end_date: datetime
    type: str = Field(min_length=1, max_length=30)


class SuggestionStatusUpdate(BaseModel):
    status: Literal["처리전", "처리중", "처리완료"]


# 건의사항 상태 흐름: 회원이 등록하면 '처리전' → 관리자가 확인하면 '처리중'
# → 처리를 끝내면 '처리완료'. (신규 등록 시 기본값 '처리전'은
# Suggestion 모델의 status 컬럼 default 및 건의사항 등록 API에서 설정합니다.)
SUGGESTION_STATUS_FLOW = ["처리전", "처리중", "처리완료"]


# ---------------------------------------------------------------------
# 공통 함수
# ---------------------------------------------------------------------
def normalize_station_name(name: str) -> str:
    """'잠실'과 '잠실역'을 최대한 동일하게 처리합니다."""
    return name.strip()


def get_station_by_name(session: Session, station_name: str) -> SubwayStation:
    cleaned = normalize_station_name(station_name)

    candidates = {cleaned}
    if cleaned.endswith("역"):
        candidates.add(cleaned[:-1])
    else:
        candidates.add(f"{cleaned}역")

    station = session.scalar(
        select(SubwayStation).where(
            SubwayStation.station_name.in_(candidates)
        )
    )

    if station is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"'{station_name}' 지하철역을 찾을 수 없습니다.",
        )

    return station


def serialize_user(user: User) -> dict:
    return {
        "id": user.id,
        "email": user.email,
        "name": user.name,
        "created_at": user.created_at,
        "last_login_at": getattr(user, "last_login_at", None),
        "role": user.role,
        "is_active": getattr(user, "is_active", True),
    }


# ---------------------------------------------------------------------
# 통계 카드
# ---------------------------------------------------------------------
@router.get("/stats/summary")
def get_stats_summary(
    session: Session = Depends(get_session),
):
    today = date.today()
    week_start = today - timedelta(days=today.weekday())
    week_end = week_start + timedelta(days=6)

    total_users = session.scalar(
        select(func.count(User.id))
    ) or 0

    week_events = session.scalar(
        select(func.count(Event.id)).where(
            and_(
                Event.start_date <= week_end,
                or_(
                    Event.end_date.is_(None),
                    Event.end_date >= week_start,
                ),
            )
        )
    ) or 0

    total_suggestions = session.scalar(
        select(func.count(Suggestion.id))
    ) or 0

    return {
        "total_users": total_users,
        "week_events": week_events,
        "total_suggestions": total_suggestions,
    }



@router.get("/stats/predictions")
def get_prediction_stats(
    session: Session = Depends(get_session),
):
    """prediction_history 테이블을 기준으로 예측 이용 통계를 반환합니다."""

    total_predictions = session.scalar(
        select(func.count(PredictionHistory.id))
    ) or 0

    top_station_row = session.execute(
        select(
            SubwayStation.station_name,
            func.count(PredictionHistory.id).label(
                "prediction_count"
            ),
        )
        .join(
            PredictionHistory,
            PredictionHistory.station_id == SubwayStation.id,
        )
        .group_by(
            SubwayStation.id,
            SubwayStation.station_name,
        )
        .order_by(
            func.count(PredictionHistory.id).desc(),
            SubwayStation.id.asc(),
        )
        .limit(1)
    ).first()

    top_hour_row = session.execute(
        select(
            PredictionHistory.hour,
            func.count(PredictionHistory.id).label(
                "prediction_count"
            ),
        )
        .group_by(PredictionHistory.hour)
        .order_by(
            func.count(PredictionHistory.id).desc(),
            PredictionHistory.hour.asc(),
        )
        .limit(1)
    ).first()

    return {
        "total_predictions": int(total_predictions),
        "top_station": (
            top_station_row.station_name
            if top_station_row
            else None
        ),
        "top_hour": (
            int(top_hour_row.hour)
            if top_hour_row
            else None
        ),
    }



def _find_project_root() -> Path:
    current = Path(__file__).resolve()
    for candidate in [current.parent, *current.parents]:
        if (candidate / "models_pkl").exists():
            return candidate
    return current.parent.parent


def _resolve_artifact_path(models_dir: Path, preferred_name: str, glob_pattern: str) -> Path:
    """
    models_pkl 폴더 안에서 아티팩트 파일을 찾는다.
    - 우선 정확한 파일명(preferred_name)을 찾고,
    - 없으면 glob_pattern(예: 'subway_final_model*.pkl')으로 찾아서
      가장 최근에 수정된 파일을 사용한다.
    (버전 접미사(_v9, _v10 등)가 붙거나 빠지는 경우 모두 대응하기 위함)
    """
    exact = models_dir / preferred_name
    if exact.exists():
        return exact

    candidates = sorted(
        models_dir.glob(glob_pattern),
        key=lambda p: p.stat().st_mtime if p.exists() else 0,
        reverse=True,
    )
    if candidates:
        return candidates[0]

    return exact  # 존재하지 않아도 반환 (이후 .exists() 체크에서 걸러짐)


_MODELS_DIR = _find_project_root() / "models_pkl"
MODEL_ARTIFACT_PATH = _resolve_artifact_path(
    _MODELS_DIR, "subway_final_model.pkl", "subway_final_model*.pkl"
)
HOLDOUT_PREDICTIONS_CSV_PATH = _resolve_artifact_path(
    _MODELS_DIR,
    "subway_2025_holdout_predictions.csv",
    "subway_2025_holdout_predictions*.csv",
)

def _load_model_artifact() -> dict | None:
    if not MODEL_ARTIFACT_PATH.exists():
        print(f"[경고] 모델 아티팩트를 찾을 수 없습니다: {MODEL_ARTIFACT_PATH}")
        return None
    try:
        return joblib.load(MODEL_ARTIFACT_PATH)
    except Exception as e:
        print(f"[에러] 모델 로딩 실패: {e}")
        return None


def _load_holdout_predictions() -> pd.DataFrame | None:
    """
    models_pkl/subway_2025_holdout_predictions*.csv 를 읽어온다.
    (이 CSV는 노트북에서 holdout_predictions_df를 그대로 저장해둔 것으로,
    모델 pkl 자체에는 행 단위 실제값/예측값이 들어있지 않기 때문에
    산점도의 실제 데이터 소스는 이 CSV다. pkl은 model_name/version 같은
    메타데이터를 보강하는 용도로만 함께 사용한다.)
    """
    if not HOLDOUT_PREDICTIONS_CSV_PATH.exists():
        print(f"[경고] holdout 예측 CSV를 찾을 수 없습니다: {HOLDOUT_PREDICTIONS_CSV_PATH}")
        return None
    try:
        df = pd.read_csv(HOLDOUT_PREDICTIONS_CSV_PATH, encoding="utf-8-sig")
    except Exception as e:
        print(f"[에러] holdout 예측 CSV 로딩 실패: {e}")
        return None

    if {"actual", "prediction"} - set(df.columns):
        return df

    # 노트북의 holdout_analysis_df 생성 로직과 동일하게 파생 컬럼 계산
    if "use_date" in df.columns:
        df["use_date"] = pd.to_datetime(df["use_date"], errors="coerce")

    df["error"] = df["prediction"] - df["actual"]
    df["absolute_error"] = df["error"].abs()
    df["absolute_percentage_error"] = (
        df["absolute_error"] / df["actual"].replace(0, np.nan) * 100
    )
    return df


@router.get("/stats/model-performance")
def get_model_performance(
        model: str | None = Query(
            default=None,
            description="비교해서 볼 모델 이름",
        ),
):
    artifact = _load_model_artifact()

    if artifact is None:
        return {
            "model_name": "모델 정보 없음",
            "best_model_name": "-",
            "version": "-",
            "train_period": "-",
            "test_period": "-",
            "metrics_source": "unavailable",
            "rmsle": 0.0,
            "rmse": 0.0,
            "mae": 0.0,
            "r2": 0.0,
            "available_models": [],
        }

    best_model_name = artifact.get("model_name", "-")
    version = artifact.get("version", "-")

    train_period = artifact.get("train_period") or {}
    holdout_period = artifact.get("holdout_period") or {}

    train_period_label = (
        f"{str(train_period.get('start', ''))[:4]}~{str(train_period.get('end', ''))[:4]}"
        if isinstance(train_period, dict) and train_period
        else "2022~2024"
    )
    test_period_label = (
        f"{str(holdout_period.get('start', ''))[:4]} Hold-out"
        if isinstance(holdout_period, dict) and holdout_period
        else "2025 Hold-out"
    )

    development_scores = artifact.get("development_scores", [])

    available_models = []
    if isinstance(development_scores, list):
        available_models = [
            row.get("model") for row in development_scores if isinstance(row, dict) and row.get("model")
        ]
    elif hasattr(development_scores, "to_dict"):  # pandas DataFrame인 경우
        dev_list = development_scores.to_dict(orient="records")
        available_models = [row.get("model") for row in dev_list if row.get("model")]
        development_scores = dev_list

    selected_model = model or best_model_name

    # 지표 검색
    metrics = {}
    metrics_source = "validation"

    if selected_model == best_model_name and artifact.get("holdout_metrics"):
        metrics = artifact["holdout_metrics"]
        metrics_source = "holdout"
    else:
        row = next(
            (r for r in development_scores if isinstance(r, dict) and r.get("model") == selected_model),
            None,
        )
        if row:
            metrics = row
        elif artifact.get("holdout_metrics"):
            metrics = artifact["holdout_metrics"]

    return {
        "model_name": selected_model,
        "best_model_name": best_model_name,
        "version": version,
        "train_period": train_period_label,
        "test_period": test_period_label,
        "metrics_source": metrics_source,
        "rmsle": round(float(metrics.get("rmsle") or 0.0), 4),
        "rmse": round(float(metrics.get("rmse") or 0.0), 2),
        "mae": round(float(metrics.get("mae") or 0.0), 2),
        "r2": round(float(metrics.get("r2") or 0.0), 4),
        "available_models": available_models,
    }


@router.get("/stats/holdout-scatter")
def get_holdout_scatter(
    max_points: int = Query(
        default=3000,
        ge=100,
        le=20000,
        description="브라우저에 그릴 최대 산점도 포인트 수(너무 많으면 다운샘플링)",
    ),
):
    """
    학습 시 저장해둔 `models_pkl/subway_2025_holdout_predictions*.csv`
    (노트북의 holdout_analysis_df와 동일한 실제값 vs 예측값)를 읽어와
    관리자 홈 화면 산점도에 사용할 형태로 내려줍니다.

    참고: `subway_final_model.pkl`에는 학습된 모델 객체와 rmse/r2 같은
    집계 지표만 저장돼 있고, 행 단위 실제값/예측값 쌍은 들어있지 않습니다.
    그 데이터의 실제 출처는 이 CSV이며, pkl은 아래 `structure`/`version`
    같은 모델 메타데이터를 보강하는 용도로만 함께 사용합니다.

    CSV에는 최소한 `actual`, `prediction` 컬럼이 있어야 합니다.
    """
    df = _load_holdout_predictions()

    if df is None:
        raise HTTPException(
            status_code=404,
            detail=(
                f"holdout 예측 CSV를 찾을 수 없습니다: {HOLDOUT_PREDICTIONS_CSV_PATH}"
            ),
        )

    missing_columns = {"actual", "prediction"} - set(df.columns)
    if missing_columns:
        raise HTTPException(
            status_code=500,
            detail=(
                f"CSV에 필요한 컬럼이 없습니다: {sorted(missing_columns)} "
                f"(현재 컬럼: {list(df.columns)})"
            ),
        )

    optional_cols = [c for c in ("use_date", "absolute_percentage_error") if c in df.columns]
    df = df[["actual", "prediction", *optional_cols]].dropna(subset=["actual", "prediction"])

    def _row_to_point(row) -> dict:
        point = {"actual": float(row.actual), "prediction": float(row.prediction)}
        if "absolute_percentage_error" in optional_cols and pd.notna(row.absolute_percentage_error):
            point["absolute_percentage_error"] = round(float(row.absolute_percentage_error), 2)
        if "use_date" in optional_cols and pd.notna(row.use_date):
            point["use_date"] = str(row.use_date.date()) if hasattr(row.use_date, "date") else str(row.use_date)
        return point

    points = [_row_to_point(row) for row in df.itertuples(index=False)]

    total_points = len(points)

    if total_points == 0:
        raise HTTPException(
            status_code=404,
            detail="holdout 예측 CSV에 유효한 데이터가 없습니다.",
        )

    if total_points > max_points:
        step = total_points / max_points
        sampled = [points[int(i * step)] for i in range(max_points)]
    else:
        sampled = points

    max_value = max(
        max((p["actual"] for p in sampled), default=0.0),
        max((p["prediction"] for p in sampled), default=0.0),
    )

    artifact = _load_model_artifact()
    if artifact:
        base_names = artifact.get("ensemble_base_names") or []
        model_name = artifact.get("model_name", "-")
        structure = (
            f"{model_name} (Ensemble: {' + '.join(base_names)})"
            if base_names
            else model_name
        )
        version = artifact.get("version", "-")
    else:
        structure = "-"
        version = "-"

    return {
        "total_points": total_points,
        "sampled_points": len(sampled),
        "max_value": round(max_value, 2),
        "points": sampled,
        "structure": structure,
        "version": version,
    }


# ---------------------------------------------------------------------
# 차트 통계
# ---------------------------------------------------------------------
@router.get("/stats/daily-turnover")
def get_daily_turnover(
    session: Session = Depends(get_session),
):
    period_start, period_end = session.execute(
        select(
            func.min(SubwayHourly.use_date),
            func.max(SubwayHourly.use_date),
        )
    ).one()

    # MySQL DAYOFWEEK: 일=1, 월=2, ... 토=7
    rows = session.execute(
        select(
            func.dayofweek(SubwayHourly.use_date).label("weekday"),
            func.avg(SubwayHourly.passenger_count).label("avg_count"),
        )
        .group_by(func.dayofweek(SubwayHourly.use_date))
        .order_by(func.dayofweek(SubwayHourly.use_date))
    ).all()

    value_map = {int(day): float(avg or 0) for day, avg in rows}
    day_order = [
        (2, "월"), (3, "화"), (4, "수"), (5, "목"),
        (6, "금"), (7, "토"), (1, "일"),
    ]

    return {
        "period_start": period_start,
        "period_end": period_end,
        "labels": [label for _, label in day_order],
        "values": [round(value_map.get(day, 0), 2) for day, _ in day_order],
    }


@router.get("/stats/hourly-congestion")
def get_hourly_congestion(
    session: Session = Depends(get_session),
):
    period_start, period_end = session.execute(
        select(
            func.min(SubwayHourly.use_date),
            func.max(SubwayHourly.use_date),
        )
    ).one()

    rows = session.execute(
        select(
            SubwayHourly.hour,
            func.avg(SubwayHourly.passenger_count).label("avg_count"),
        )
        .group_by(SubwayHourly.hour)
        .order_by(SubwayHourly.hour)
    ).all()

    return {
        "period_start": period_start,
        "period_end": period_end,
        "labels": [f"{int(hour)}시" for hour, _ in rows],
        "values": [round(float(avg or 0), 2) for _, avg in rows],
    }


@router.get("/stats/monthly-turnover")
def get_monthly_turnover(
    session: Session = Depends(get_session),
):
    period_start, period_end = session.execute(
        select(
            func.min(SubwayHourly.use_date),
            func.max(SubwayHourly.use_date),
        )
    ).one()

    rows = session.execute(
        select(
            extract("month", SubwayHourly.use_date).label("month"),
            func.avg(SubwayHourly.passenger_count).label("avg_count"),
        )
        .group_by(extract("month", SubwayHourly.use_date))
        .order_by(extract("month", SubwayHourly.use_date))
    ).all()

    value_map = {int(month): float(avg or 0) for month, avg in rows}

    return {
        "period_start": period_start,
        "period_end": period_end,
        "labels": [f"{month}월" for month in range(1, 13)],
        "values": [round(value_map.get(month, 0), 2) for month in range(1, 13)],
    }


@router.get("/stats/station-issues")
def get_station_issues(
    session: Session = Depends(get_session),
):
    target_station_names = [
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

    stations = session.execute(
        select(SubwayStation)
        .where(SubwayStation.station_name.in_(target_station_names))
    ).scalars().all()

    # 지정한 순서대로 출력
    station_map = {
        station.station_name: station
        for station in stations
    }

    ordered_stations = [
        station_map[name]
        for name in target_station_names
        if name in station_map
    ]

    items = []

    for station in ordered_stations:
        event_count = session.scalar(
            select(func.count(Event.id)).where(
                Event.station_id == station.id
            )
        ) or 0

        suggestion_count = session.scalar(
            select(func.count(Suggestion.id)).where(
                Suggestion.station_id == station.id
            )
        ) or 0

        pending_count = session.scalar(
            select(func.count(Suggestion.id)).where(
                Suggestion.station_id == station.id,
                Suggestion.status.in_(["처리전", "처리중"]),
            )
        ) or 0

        items.append({
            "station": station.station_name,
            "event_count": event_count,
            "suggestion_count": suggestion_count,
            "pending_count": pending_count,
            "has_issue": pending_count > 0,
        })

    return {"items": items}


# ---------------------------------------------------------------------
# 회원 관리
# ---------------------------------------------------------------------
@router.get("/users")
def get_users(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=15, ge=1, le=100),
    search: str | None = Query(default=None),
    session: Session = Depends(get_session),
):
    conditions = []

    if search:
        keyword = f"%{search.strip()}%"
        conditions.append(
            or_(
                User.email.ilike(keyword),
                User.name.ilike(keyword),
            )
        )

    count_stmt = select(func.count(User.id))
    list_stmt = select(User)

    if conditions:
        count_stmt = count_stmt.where(*conditions)
        list_stmt = list_stmt.where(*conditions)

    total = session.scalar(count_stmt) or 0

    users = session.execute(
        list_stmt
        .order_by(User.id.desc())
        .offset((page - 1) * size)
        .limit(size)
    ).scalars().all()

    return {
        "total": total,
        "page": page,
        "size": size,
        "items": [serialize_user(user) for user in users],
    }


@router.patch("/users/{user_id}/role")
def update_user_role(
    user_id: int,
    body: UserRoleUpdate,
    session: Session = Depends(get_session),
):
    user = session.get(User, user_id)

    if user is None:
        raise HTTPException(status_code=404, detail="회원을 찾을 수 없습니다.")

    user.role = body.role
    session.commit()

    return {
        "message": "회원 권한이 변경되었습니다.",
        "id": user.id,
        "role": user.role,
    }


@router.patch("/users/{user_id}/status")
def update_user_status(
    user_id: int,
    body: UserStatusUpdate,
    session: Session = Depends(get_session),
):
    user = session.get(User, user_id)

    if user is None:
        raise HTTPException(status_code=404, detail="회원을 찾을 수 없습니다.")

    if not hasattr(user, "is_active"):
        raise HTTPException(
            status_code=500,
            detail="User 모델에 is_active 컬럼이 없습니다. 제공된 모델 수정과 SQL을 먼저 적용하세요.",
        )

    user.is_active = body.is_active
    session.commit()

    return {
        "message": "회원 상태가 변경되었습니다.",
        "id": user.id,
        "is_active": user.is_active,
    }


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: int,
    session: Session = Depends(get_session),
):
    user = session.get(User, user_id)

    if user is None:
        raise HTTPException(status_code=404, detail="회원을 찾을 수 없습니다.")

    session.delete(user)
    session.commit()
    return None


# ---------------------------------------------------------------------
# 이벤트 관리
# 기존 Event 모델:
# event_name -> admin.html의 title
# district   -> admin.html의 event_type 용도로 임시 사용
#
# [중요] start_date / end_date 에 시간(시:분) 정보까지 저장하려면
# models/models.py 의 Event.start_date, Event.end_date 컬럼 타입이
# sqlalchemy.Date 가 아니라 sqlalchemy.DateTime 이어야 하고,
# 실제 DB 컬럼 타입도 DATE가 아닌 DATETIME(또는 TIMESTAMP)이어야 합니다.
# 컬럼이 DATE 타입인 경우 아래에서 datetime으로 넘겨도 시간 정보는
# 저장 시 잘려나갈 수 있으니, 필요하다면 컬럼 타입을 먼저 변경해주세요.
# ---------------------------------------------------------------------
@router.get("/events")
def get_events(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=15, ge=1, le=100),
    search: str | None = Query(default=None),
    session: Session = Depends(get_session),
):
    conditions = []

    if search:
        keyword = f"%{search.strip()}%"
        conditions.append(
            or_(
                Event.event_name.ilike(keyword),
                SubwayStation.station_name.ilike(keyword),
                Event.district.ilike(keyword),
            )
        )

    count_stmt = (
        select(func.count(Event.id))
        .select_from(Event)
        .join(SubwayStation, SubwayStation.id == Event.station_id)
    )

    list_stmt = (
        select(Event, SubwayStation.station_name)
        .join(SubwayStation, SubwayStation.id == Event.station_id)
    )

    if conditions:
        count_stmt = count_stmt.where(*conditions)
        list_stmt = list_stmt.where(*conditions)

    total = session.scalar(count_stmt) or 0

    rows = session.execute(
        list_stmt
        .order_by(Event.start_date.desc(), Event.id.desc())
        .offset((page - 1) * size)
        .limit(size)
    ).all()

    items = [
        {
            "id": event.id,
            "title": event.event_name,
            "station_name": station_name,
            "event_type": event.district or "기타",
            "start_date": event.start_date,
            "end_date": event.end_date or event.start_date,
        }
        for event, station_name in rows
    ]

    return {
        "total": total,
        "page": page,
        "size": size,
        "items": items,
    }


@router.post("/events", status_code=status.HTTP_201_CREATED)
def create_event(
    body: EventCreate,
    session: Session = Depends(get_session),
):
    if body.end_date < body.start_date:
        raise HTTPException(
            status_code=422,
            detail="종료일은 시작일보다 빠를 수 없습니다.",
        )

    station = get_station_by_name(session, body.station)

    event = Event(
        station_id=station.id,
        event_name=body.title,
        district=body.type,
        start_date=body.start_date,
        end_date=body.end_date,
        event_count=1,
    )

    session.add(event)

    try:
        session.commit()
        session.refresh(event)
    except Exception:
        session.rollback()
        raise HTTPException(
            status_code=409,
            detail="동일한 역·행사명·시작일의 이벤트가 이미 존재하거나 저장에 실패했습니다.",
        )

    return {
        "id": event.id,
        "message": "이벤트가 등록되었습니다.",
    }


@router.delete("/events/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_event(
    event_id: int,
    session: Session = Depends(get_session),
):
    event = session.get(Event, event_id)

    if event is None:
        raise HTTPException(status_code=404, detail="이벤트를 찾을 수 없습니다.")

    session.delete(event)
    session.commit()
    return None


# ---------------------------------------------------------------------
# 회원 건의사항
# ---------------------------------------------------------------------
@router.get("/suggestions")
def get_suggestions(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=15, ge=1, le=100),
    session: Session = Depends(get_session),
):
    total = session.scalar(select(func.count(Suggestion.id))) or 0

    rows = session.execute(
        select(Suggestion, User.name, SubwayStation.station_name)
        .join(User, User.id == Suggestion.user_id)
        .join(SubwayStation, SubwayStation.id == Suggestion.station_id)
        .order_by(Suggestion.created_at.desc(), Suggestion.id.desc())
        .offset((page - 1) * size)
        .limit(size)
    ).all()

    return {
        "total": total,
        "page": page,
        "size": size,
        "items": [
            {
                "id": suggestion.id,
                "member_name": member_name,
                "station": station_name,
                "created_at": suggestion.created_at,
                "content": suggestion.content,
                "suggestion_time": suggestion.suggestion_time,
                "status": suggestion.status,
            }
            for suggestion, member_name, station_name in rows
        ],
    }


@router.patch("/suggestions/{suggestion_id}")
def update_suggestion_status(
    suggestion_id: int,
    body: SuggestionStatusUpdate,
    session: Session = Depends(get_session),
):
    suggestion = session.get(Suggestion, suggestion_id)

    if suggestion is None:
        raise HTTPException(status_code=404, detail="건의사항을 찾을 수 없습니다.")

    suggestion.status = body.status
    session.commit()

    return {
        "message": "건의사항 상태가 변경되었습니다.",
        "id": suggestion.id,
        "status": suggestion.status,
    }