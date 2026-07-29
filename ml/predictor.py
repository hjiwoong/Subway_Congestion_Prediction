"""
FastAPI 서비스용 지하철 승객 수 예측 모듈

역할
1. 저장된 v10 pkl artifact를 한 번만 로드
2. preprocess.py를 이용해 모델 입력 Feature 생성
3. LightGBM 모델로 승객 수 예측
4. 음수 예측값을 0으로 보정하여 반환

주의
- 이 파일은 모델을 다시 학습하지 않는다.
- 모델 학습 당시 저장한 feature_columns와 history_tables를 그대로 사용한다.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd

from ml.preprocess import prepare_prediction_features


# =========================================================
# 프로젝트 및 모델 경로
# =========================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DEFAULT_MODEL_PATH = (
    PROJECT_ROOT
    / "models_pkl"
    / "subway_final_model_v10.pkl"
)


# =========================================================
# 모델 artifact 로드
# =========================================================

@lru_cache(maxsize=1)
def load_model_artifact(
    model_path: str | Path = DEFAULT_MODEL_PATH,
) -> dict[str, Any]:
    """
    저장된 모델 artifact를 로드한다.

    lru_cache를 사용하므로 서버 실행 중 pkl 파일을 매 요청마다
    다시 읽지 않고 최초 한 번만 메모리에 로드한다.
    """

    resolved_path = Path(model_path).resolve()

    if not resolved_path.exists():
        raise FileNotFoundError(
            "모델 파일을 찾을 수 없습니다: "
            f"{resolved_path}"
        )

    if not resolved_path.is_file():
        raise FileNotFoundError(
            "모델 경로가 파일이 아닙니다: "
            f"{resolved_path}"
        )

    try:
        artifact = joblib.load(resolved_path)
    except Exception as error:
        raise RuntimeError(
            "모델 pkl 파일을 불러오는 중 오류가 발생했습니다."
        ) from error

    if not isinstance(artifact, dict):
        raise TypeError(
            "모델 pkl의 최상위 객체는 dict여야 합니다."
        )

    required_keys = [
        "model",
        "model_name",
        "feature_columns",
        "history_tables",
        "history_fallback_value",
    ]

    missing_keys = [
        key
        for key in required_keys
        if key not in artifact
    ]

    if missing_keys:
        raise KeyError(
            "모델 artifact에 필요한 항목이 없습니다: "
            f"{missing_keys}"
        )

    model = artifact["model"]

    if not hasattr(model, "predict"):
        raise TypeError(
            "artifact['model']에 predict() 메서드가 없습니다."
        )

    return artifact


# =========================================================
# 승객 수 예측
# =========================================================

def predict_passenger_counts(
    input_df: pd.DataFrame,
    model_path: str | Path = DEFAULT_MODEL_PATH,
) -> np.ndarray:
    """
    한 행 또는 여러 행의 입력 데이터에 대해 승객 수를 예측한다.

    Parameters
    ----------
    input_df:
        DB에서 조회한 역, 날짜, 시간, 날씨, 상권,
        유동인구, 행사, 학교 데이터가 포함된 DataFrame

    model_path:
        v10 pkl 모델 파일 경로

    Returns
    -------
    np.ndarray
        각 입력 행에 대응하는 음수가 아닌 승객 수 예측값
    """

    if not isinstance(input_df, pd.DataFrame):
        raise TypeError(
            "input_df는 pandas DataFrame이어야 합니다."
        )

    if input_df.empty:
        raise ValueError("예측할 입력 데이터가 없습니다.")

    artifact = load_model_artifact(model_path)

    model_input = prepare_prediction_features(
        input_df=input_df,
        artifact=artifact,
    )

    try:
        predictions = artifact["model"].predict(model_input)
    except Exception as error:
        raise RuntimeError(
            "모델 예측 중 오류가 발생했습니다."
        ) from error
    predictions = np.expm1(predictions)

    predictions = np.asarray(
        predictions,
        dtype=float,
    ).reshape(-1)

    if len(predictions) != len(input_df):
        raise ValueError(
            "입력 데이터 행 수와 예측 결과 개수가 일치하지 않습니다. "
            f"입력: {len(input_df):,}행, "
            f"예측: {len(predictions):,}개"
        )

    if not np.isfinite(predictions).all():
        invalid_count = int(
            (~np.isfinite(predictions)).sum()
        )

        raise ValueError(
            "예측 결과에 NaN 또는 무한값이 있습니다: "
            f"{invalid_count:,}개"
        )

    # 회귀 모델이 반환할 수 있는 음수 예측값 방지
    predictions = np.maximum(predictions, 0)

    return predictions


def predict_passenger_count(
    input_df: pd.DataFrame,
    model_path: str | Path = DEFAULT_MODEL_PATH,
) -> float:
    """
    입력 데이터가 한 행일 때 승객 수 예측값 하나를 반환한다.
    """

    if len(input_df) != 1:
        raise ValueError(
            "predict_passenger_count()에는 정확히 한 행만 전달해야 합니다. "
            f"현재 입력: {len(input_df):,}행"
        )

    predictions = predict_passenger_counts(
        input_df=input_df,
        model_path=model_path,
    )

    return float(predictions[0])


# =========================================================
# 모델 정보 확인
# =========================================================

def get_model_info(
    model_path: str | Path = DEFAULT_MODEL_PATH,
) -> dict[str, Any]:
    """
    현재 서비스에 로드된 모델의 기본 정보를 반환한다.
    """

    artifact = load_model_artifact(model_path)

    return {
        "version": artifact.get("version", "unknown"),
        "model_name": artifact["model_name"],
        "feature_count": len(artifact["feature_columns"]),
        "feature_columns": list(
            artifact["feature_columns"]
        ),
    }