"""
FastAPI 서비스용 지하철 승객 수 예측 전처리 모듈

역할
1. 날짜 관련 파생변수 생성
2. 요일별 매출·유동인구 선택
3. 시간 구간별 매출·유동인구 선택
4. 시간 및 날씨 파생변수 생성
5. 학습 시 저장한 과거 이용 통계 결합
6. 모델 학습 당시 Feature 순서로 정렬

주의
- 이 파일은 모델을 학습하지 않는다.
- DB 등에서 조회한 원본 Feature를 모델 입력 형태로 변환한다.
- v10 노트북과 동일한 계산식을 사용해야 한다.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd


# =========================================================
# 최종 Feature 목록은 pkl의 artifact["feature_columns"]를 사용한다.
# 학습·서비스 간 컬럼 불일치를 막기 위해 이 파일에는 하드코딩하지 않는다.

# =========================================================
# 요일별 원본 컬럼 매핑
# MySQL DAYOFWEEK 기준
# 일요일=1, 월요일=2, ..., 토요일=7
# =========================================================

SALES_BY_WEEKDAY = {
    1: "sun_sales",
    2: "mon_sales",
    3: "tue_sales",
    4: "wed_sales",
    5: "thu_sales",
    6: "fri_sales",
    7: "sat_sales",
}

POPULATION_BY_WEEKDAY = {
    1: "sun_population",
    2: "mon_population",
    3: "tue_population",
    4: "wed_population",
    5: "thu_population",
    6: "fri_population",
    7: "sat_population",
}


# 시간 구간별 매출·유동인구 원본 컬럼
HOUR_RANGES = [
    (0, 6, "00_06"),
    (6, 11, "06_11"),
    (11, 14, "11_14"),
    (14, 17, "14_17"),
    (17, 21, "17_21"),
    (21, 24, "21_24"),
]


# v10 pkl에서 실제로 확인된 과거 통계표 구조
HISTORY_TABLE_SCHEMAS = {
    "station_hour": {
        "merge_keys": ["station_id", "hour"],
        "value_columns": [
            "station_hour_mean",
            "station_hour_std",
            "station_hour_median",
        ],
    },
    "station_weekday_hour": {
        "merge_keys": ["station_id", "day_of_week", "hour"],
        "value_columns": ["station_weekday_hour_mean"],
    },
    "station_month_hour": {
        "merge_keys": ["station_id", "month", "hour"],
        "value_columns": ["station_month_hour_mean"],
    },
    "station_holiday_hour": {
        "merge_keys": ["station_id", "is_holiday", "hour"],
        "value_columns": ["station_holiday_hour_mean"],
    },
}


# =========================================================
# 입력값 검증
# =========================================================

def validate_required_columns(
    df: pd.DataFrame,
    required_columns: list[str],
    step_name: str,
) -> None:
    """
    전처리 단계에 필요한 컬럼이 존재하는지 검사한다.

    Parameters
    ----------
    df:
        검사할 DataFrame
    required_columns:
        필수 컬럼 목록
    step_name:
        오류 메시지에 표시할 전처리 단계명
    """

    missing_columns = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"[{step_name}] 필요한 컬럼이 없습니다: "
            f"{missing_columns}"
        )



def validate_artifact(artifact: dict[str, Any]) -> None:
    """v10 pkl artifact의 필수 키와 과거 통계표 구조를 검사한다."""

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
            "pkl artifact에 필요한 항목이 없습니다: "
            f"{missing_keys}"
        )

    feature_columns = artifact["feature_columns"]

    if not isinstance(feature_columns, (list, tuple)):
        raise TypeError(
            "artifact['feature_columns']는 list 또는 tuple이어야 합니다."
        )

    if len(feature_columns) == 0:
        raise ValueError(
            "artifact['feature_columns']가 비어 있습니다."
        )

    history_tables = artifact["history_tables"]

    if not isinstance(history_tables, dict):
        raise TypeError(
            "artifact['history_tables']는 dict이어야 합니다."
        )

    for table_name, schema in HISTORY_TABLE_SCHEMAS.items():
        if table_name not in history_tables:
            raise KeyError(
                f"history_tables에 '{table_name}'이 없습니다."
            )

        history_df = history_tables[table_name]

        if not isinstance(history_df, pd.DataFrame):
            raise TypeError(
                f"history_tables['{table_name}']는 "
                "pandas DataFrame이어야 합니다."
            )

        required_columns = [
            *schema["merge_keys"],
            *schema["value_columns"],
        ]

        validate_required_columns(
            df=history_df,
            required_columns=required_columns,
            step_name=f"{table_name} 통계표 검사",
        )

        duplicate_count = history_df.duplicated(
            subset=schema["merge_keys"]
        ).sum()

        if duplicate_count > 0:
            raise ValueError(
                f"history_tables['{table_name}']에 "
                f"병합 키 중복이 {duplicate_count:,}행 있습니다."
            )

    try:
        float(artifact["history_fallback_value"])
    except (TypeError, ValueError) as error:
        raise TypeError(
            "artifact['history_fallback_value']는 숫자여야 합니다."
        ) from error

def validate_input_values(df: pd.DataFrame) -> None:
    """역 번호, 날짜 및 시간 입력값의 기본 범위를 검사한다."""

    validate_required_columns(
        df=df,
        required_columns=[
            "station_id",
            "use_date",
            "hour",
        ],
        step_name="기본 입력 검증",
    )

    if df.empty:
        raise ValueError("예측할 데이터가 없습니다.")

    if df["station_id"].isna().any():
        raise ValueError("station_id에는 결측값을 넣을 수 없습니다.")

    if df["hour"].isna().any():
        raise ValueError("hour에는 결측값을 넣을 수 없습니다.")

    invalid_hour_mask = ~df["hour"].between(0, 24)

    if invalid_hour_mask.any():
        invalid_hours = (
            df.loc[invalid_hour_mask, "hour"]
            .drop_duplicates()
            .tolist()
        )

        raise ValueError(
            "hour는 0 이상 24 이하이어야 합니다. "
            f"잘못된 값: {invalid_hours}"
        )


# =========================================================
# 기본 데이터 타입 정리
# =========================================================

def normalize_input_types(df: pd.DataFrame) -> pd.DataFrame:
    """API 및 DB에서 받은 입력값의 자료형을 정리한다."""

    result = df.copy()

    result["use_date"] = pd.to_datetime(
        result["use_date"],
        errors="raise",
    )

    result["station_id"] = pd.to_numeric(
        result["station_id"],
        errors="raise",
    ).astype(int)

    result["hour"] = pd.to_numeric(
        result["hour"],
        errors="raise",
    ).astype(int)

    return result


# =========================================================
# 날짜 파생변수
# =========================================================

def add_date_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    use_date를 이용해 연도·분기·월·요일·주차 파생변수를 생성한다.

    day_of_week는 v10 학습 데이터와 동일하게
    MySQL DAYOFWEEK 기준을 사용한다.

    일요일=1, 월요일=2, ..., 토요일=7
    """

    validate_required_columns(
        df=df,
        required_columns=["use_date"],
        step_name="날짜 파생변수 생성",
    )

    result = df.copy()

    result["use_date"] = pd.to_datetime(
        result["use_date"],
        errors="raise",
    )

    result["year"] = result["use_date"].dt.year.astype(int)
    result["quarter"] = result["use_date"].dt.quarter.astype(int)
    result["month"] = result["use_date"].dt.month.astype(int)

    # pandas: 월요일=0, ..., 일요일=6
    # MySQL DAYOFWEEK: 일요일=1, 월요일=2, ..., 토요일=7
    result["day_of_week"] = (
        (result["use_date"].dt.dayofweek + 1) % 7 + 1
    ).astype(int)

    result["week_of_year"] = (
        result["use_date"]
        .dt.isocalendar()
        .week
        .astype(int)
    )

    result["is_weekend"] = (
        result["day_of_week"].isin([1, 7])
    ).astype(int)

    # DB에서 공휴일 여부를 조회해서 이미 전달했다면 유지
    if "is_holiday" not in result.columns:
        result["is_holiday"] = 0

    result["is_holiday"] = (
        pd.to_numeric(
            result["is_holiday"],
            errors="coerce",
        )
        .fillna(0)
        .astype(int)
    )

    return result


# =========================================================
# 요일별 매출·유동인구 선택
# =========================================================

def add_weekday_business_features(
    df: pd.DataFrame,
) -> pd.DataFrame:
    """
    예측 날짜의 요일에 해당하는 매출과 유동인구 컬럼을 선택한다.

    예:
    월요일이면 mon_sales와 mon_population을 사용한다.
    """

    required_columns = [
        "day_of_week",
        *SALES_BY_WEEKDAY.values(),
        *POPULATION_BY_WEEKDAY.values(),
    ]

    validate_required_columns(
        df=df,
        required_columns=required_columns,
        step_name="요일별 매출·유동인구 생성",
    )

    result = df.copy()

    result["day_sales"] = np.select(
        [
            result["day_of_week"] == day
            for day in SALES_BY_WEEKDAY
        ],
        [
            result[column]
            for column in SALES_BY_WEEKDAY.values()
        ],
        default=0,
    )

    result["day_population"] = np.select(
        [
            result["day_of_week"] == day
            for day in POPULATION_BY_WEEKDAY
        ],
        [
            result[column]
            for column in POPULATION_BY_WEEKDAY.values()
        ],
        default=0,
    )

    return result


# =========================================================
# 시간 구간별 매출·유동인구 선택
# =========================================================

def add_hour_business_features(
    df: pd.DataFrame,
) -> pd.DataFrame:
    """
    예측 시간에 해당하는 구간의 매출과 유동인구를 선택한다.

    시간 구간
    - 00~06
    - 06~11
    - 11~14
    - 14~17
    - 17~21
    - 21~24
    """

    sales_columns = [
        f"sales_{suffix}"
        for _, _, suffix in HOUR_RANGES
    ]

    population_columns = [
        f"population_{suffix}"
        for _, _, suffix in HOUR_RANGES
    ]

    validate_required_columns(
        df=df,
        required_columns=[
            "hour",
            *sales_columns,
            *population_columns,
        ],
        step_name="시간대별 매출·유동인구 생성",
    )

    result = df.copy()

    result["hour_sales"] = np.select(
        [
            (result["hour"] >= start_hour)
            & (result["hour"] < end_hour)
            for start_hour, end_hour, _ in HOUR_RANGES
        ],
        [
            result[f"sales_{suffix}"]
            for _, _, suffix in HOUR_RANGES
        ],
        default=0,
    )

    result["hour_population"] = np.select(
        [
            (result["hour"] >= start_hour)
            & (result["hour"] < end_hour)
            for start_hour, end_hour, _ in HOUR_RANGES
        ],
        [
            result[f"population_{suffix}"]
            for _, _, suffix in HOUR_RANGES
        ],
        default=0,
    )

    return result


# =========================================================
# 시간 관련 파생변수
# =========================================================

def add_time_features(df: pd.DataFrame) -> pd.DataFrame:
    """시간대 및 순환형 시간 파생변수를 생성한다."""

    validate_required_columns(
        df=df,
        required_columns=[
            "hour",
            "month",
        ],
        step_name="시간 파생변수 생성",
    )

    result = df.copy()

    result["is_morning_rush"] = (
        result["hour"]
        .between(7, 9)
        .astype(int)
    )

    result["is_evening_rush"] = (
        result["hour"]
        .between(17, 19)
        .astype(int)
    )

    result["is_rush_hour"] = (
        (result["is_morning_rush"] == 1)
        | (result["is_evening_rush"] == 1)
    ).astype(int)

    result["is_daytime"] = (
        result["hour"]
        .between(6, 17)
        .astype(int)
    )

    result["is_night"] = (
        (result["hour"] >= 22)
        | (result["hour"] <= 5)
    ).astype(int)

    # 순환형 시간 변수
    result["hour_sin"] = np.sin(
        2 * np.pi * result["hour"] / 24
    )

    result["hour_cos"] = np.cos(
        2 * np.pi * result["hour"] / 24
    )

    result["month_sin"] = np.sin(
        2 * np.pi * result["month"] / 12
    )

    result["month_cos"] = np.cos(
        2 * np.pi * result["month"] / 12
    )

    return result


# =========================================================
# 날씨 관련 파생변수
# =========================================================

def add_weather_features(df: pd.DataFrame) -> pd.DataFrame:
    """강수·적설·악천후 여부를 생성한다."""

    weather_columns = [
        "temp",
        "rainfall",
        "wind_speed",
        "humid",
        "snowfall",
    ]

    validate_required_columns(
        df=df,
        required_columns=weather_columns,
        step_name="날씨 파생변수 생성",
    )

    result = df.copy()

    # 기상 데이터 결측치는 기본값으로 보완
    for column in weather_columns:
        result[column] = (
            pd.to_numeric(
                result[column],
                errors="coerce",
            )
            .fillna(0)
        )

    result["is_rain"] = (
        result["rainfall"] > 0
    ).astype(int)

    result["is_snow"] = (
        result["snowfall"] > 0
    ).astype(int)

    result["is_bad_weather"] = (
        (result["rainfall"] > 0)
        | (result["snowfall"] > 0)
        | (result["wind_speed"] >= 8)
    ).astype(int)

    return result


# =========================================================
# 과거 이용 패턴 Feature 결합
# =========================================================

def apply_history_tables(
    target_df: pd.DataFrame,
    history_tables: dict[str, pd.DataFrame],
) -> pd.DataFrame:
    """v10 pkl에 저장된 과거 승객 통계표를 예측 데이터에 병합한다."""

    result = target_df.copy()

    for table_name, schema in HISTORY_TABLE_SCHEMAS.items():
        history_df = history_tables[table_name].copy()
        merge_keys = schema["merge_keys"]

        validate_required_columns(
            df=result,
            required_columns=merge_keys,
            step_name=f"{table_name} 병합 대상",
        )

        result = result.merge(
            history_df,
            on=merge_keys,
            how="left",
            validate="many_to_one",
        )

    return result


def fill_history_feature_na(
    target_df: pd.DataFrame,
    fallback_value: float,
) -> pd.DataFrame:
    """
    과거에 존재하지 않았던 역·요일·시간 조합의 결측값을 보완한다.

    v10 노트북과 동일한 보완 규칙을 사용한다.
    """

    result = target_df.copy()

    required_history_columns = [
        "station_hour_mean",
        "station_hour_std",
        "station_hour_median",
        "station_weekday_hour_mean",
        "station_month_hour_mean",
        "station_holiday_hour_mean",
    ]

    validate_required_columns(
        df=result,
        required_columns=required_history_columns,
        step_name="과거 통계 결측값 처리",
    )

    result["station_hour_mean"] = (
        result["station_hour_mean"]
        .fillna(fallback_value)
    )

    result["station_hour_std"] = (
        result["station_hour_std"]
        .fillna(0)
    )

    result["station_hour_median"] = (
        result["station_hour_median"]
        .fillna(result["station_hour_mean"])
    )

    for column in [
        "station_weekday_hour_mean",
        "station_month_hour_mean",
        "station_holiday_hour_mean",
    ]:
        result[column] = (
            result[column]
            .fillna(result["station_hour_mean"])
        )

    return result


# =========================================================
# 숫자형 컬럼 정리
# =========================================================

def normalize_numeric_features(
    df: pd.DataFrame,
    feature_columns: list[str],
) -> pd.DataFrame:
    """pkl의 feature_columns를 기준으로 모델 입력값을 숫자형으로 변환한다."""

    result = df.copy()

    for column in feature_columns:
        if column not in result.columns:
            continue

        result[column] = pd.to_numeric(
            result[column],
            errors="coerce",
        )

    return result



# =========================================================
# 최종 Feature 검사
# =========================================================

def validate_final_features(
    df: pd.DataFrame,
    feature_columns: list[str],
) -> None:
    """최종 모델 입력 컬럼과 결측값을 검사한다."""

    missing_columns = [
        column
        for column in feature_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            "모델 입력에 필요한 Feature가 없습니다: "
            f"{missing_columns}"
        )

    null_counts = (
        df[feature_columns]
        .isnull()
        .sum()
    )

    null_columns = null_counts[
        null_counts > 0
    ].to_dict()

    if null_columns:
        raise ValueError(
            "모델 입력 Feature에 결측값이 있습니다: "
            f"{null_columns}"
        )


    non_finite_columns = {}

    for column in feature_columns:
        values = df[column].to_numpy(dtype=float)
        invalid_count = int((~np.isfinite(values)).sum())

        if invalid_count > 0:
            non_finite_columns[column] = invalid_count

    if non_finite_columns:
        raise ValueError(
            "모델 입력 Feature에 inf 또는 -inf가 있습니다: "
            f"{non_finite_columns}"
        )


# =========================================================
# FastAPI 서비스용 최종 전처리 함수
# =========================================================

def prepare_prediction_features(
    input_df: pd.DataFrame,
    artifact: dict[str, Any],
) -> pd.DataFrame:
    """
    FastAPI와 DB에서 조합한 입력 데이터를
    v10 모델이 예측할 수 있는 형태로 변환한다.

    Parameters
    ----------
    input_df:
        역, 날짜, 시간, 날씨, 매출, 유동인구,
        행사, 학교 데이터가 결합된 DataFrame

    artifact:
        subway_final_model_v10.pkl을 joblib로 불러온 객체

    Returns
    -------
    pd.DataFrame
        v10 학습 당시 Feature 순서로 정렬된 모델 입력값
    """

    validate_artifact(artifact)

    result = normalize_input_types(input_df)
    validate_input_values(result)

    # 날짜 관련 파생변수
    result = add_date_features(result)

    # 요일별 매출 및 유동인구
    result = add_weekday_business_features(result)

    # 시간 구간별 매출 및 유동인구
    result = add_hour_business_features(result)

    # 시간 파생변수
    result = add_time_features(result)

    # 날씨 파생변수
    result = add_weather_features(result)

    # pkl에 저장된 2022~2024 과거 이용 패턴 결합
    result = apply_history_tables(
        target_df=result,
        history_tables=artifact["history_tables"],
    )

    result = fill_history_feature_na(
        target_df=result,
        fallback_value=float(
            artifact["history_fallback_value"]
        ),
    )

    # 학습 당시 Feature 목록을 pkl 기준으로 가져온다.
    artifact_feature_columns = list(
        artifact["feature_columns"]
    )

    result = normalize_numeric_features(
        df=result,
        feature_columns=artifact_feature_columns,
    )

    validate_final_features(
        df=result,
        feature_columns=artifact_feature_columns,
    )

    # 모델 학습 당시 컬럼 순서를 정확히 유지
    model_input = result[
        artifact_feature_columns
    ].copy()

    return model_input