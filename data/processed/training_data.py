"""
머신러닝 시간대별 학습 데이터 조회 및 병합 모듈

역할
1. subway_hourly 데이터를 역·날짜·시간 단위로 조회
2. 공휴일, 날씨, 상권, 유동인구, 행사, 학교 데이터 병합
3. 대상 5개 역의 2022~2025년 시간대별 학습용 DataFrame 반환
"""

import sys
from datetime import date
from pathlib import Path

import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Engine


# =========================================================
# 1. 프로젝트 루트 경로 설정
# =========================================================

# 현재 파일:
# subway_project/data/processed/training_data.py
#
# parents[0] = processed
# parents[1] = data
# parents[2] = subway_project
PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from database.db_connection import engine


# =========================================================
# 2. 학습 대상 역 및 조회 기간
# =========================================================

TARGET_STATIONS = [
    "강남역",
    "동역사역",
    "성수역",
    "잠실역",
    "홍대입구역",
]

DEFAULT_START_DATE = "2022-01-01"
DEFAULT_END_DATE = "2025-12-31"


# =========================================================
# 3. 시간대별 학습 데이터 조회 함수
# =========================================================

def load_training_data(
    start_date: str | date = DEFAULT_START_DATE,
    end_date: str | date = DEFAULT_END_DATE,
    target_stations: list[str] | None = None,
    db_engine: Engine = engine,
) -> pd.DataFrame:
    """
    DB에서 역·날짜·시간 단위의 머신러닝 학습 데이터를 조회한다.

    Parameters
    ----------
    start_date:
        조회 시작 날짜

    end_date:
        조회 종료 날짜

    target_stations:
        조회할 역명 목록. 생략하면 프로젝트 대상 5개 역을 사용한다.

    db_engine:
        SQLAlchemy Engine

    Returns
    -------
    pd.DataFrame
        역·날짜·시간 단위로 외부 데이터가 병합된 DataFrame
    """

    if target_stations is None:
        target_stations = TARGET_STATIONS

    if not target_stations:
        raise ValueError("조회할 역 목록이 비어 있습니다.")

    station_placeholders = ", ".join(
        f":station_{index}"
        for index in range(len(target_stations))
    )

    sql = text(
        f"""
        WITH subway_hourly_base AS (
            SELECT
                station_id,
                use_date,
                hour,
                passenger_count
            FROM subway_hourly
            WHERE use_date BETWEEN :start_date AND :end_date
              AND passenger_count > 0
        ),

        event_daily AS (
            SELECT
                station_id,
                start_date AS event_date,
                COUNT(DISTINCT event_name) AS event_count
            FROM event
            WHERE start_date BETWEEN :start_date AND :end_date
            GROUP BY
                station_id,
                start_date
        )

        SELECT
            -- 기본 식별 정보 및 예측 대상
            d.station_id,
            s.station_name,
            d.use_date,
            d.hour,
            d.passenger_count,

            -- 날짜 특성
            YEAR(d.use_date) AS year,
            QUARTER(d.use_date) AS quarter,
            MONTH(d.use_date) AS month,
            DAYOFMONTH(d.use_date) AS day,
            DAYOFWEEK(d.use_date) AS day_of_week,
            WEEKOFYEAR(d.use_date) AS week_of_year,

            CASE
                WHEN DAYOFWEEK(d.use_date) IN (1, 7) THEN 1
                ELSE 0
            END AS is_weekend,

            CASE
                WHEN h.holiday_date IS NOT NULL THEN 1
                ELSE 0
            END AS is_holiday,

            -- 날씨 특성
            COALESCE(w.temp, 0) AS temp,
            COALESCE(w.rainfall, 0) AS rainfall,
            COALESCE(w.wind_speed, 0) AS wind_speed,
            COALESCE(w.humid, 0) AS humid,
            COALESCE(w.snowfall, 0) AS snowfall,

            -- 상권 매출 특성
            COALESCE(st.mon_sales, 0) AS mon_sales,
            COALESCE(st.tue_sales, 0) AS tue_sales,
            COALESCE(st.wed_sales, 0) AS wed_sales,
            COALESCE(st.thu_sales, 0) AS thu_sales,
            COALESCE(st.fri_sales, 0) AS fri_sales,
            COALESCE(st.sat_sales, 0) AS sat_sales,
            COALESCE(st.sun_sales, 0) AS sun_sales,

            COALESCE(st.sales_00_06, 0) AS sales_00_06,
            COALESCE(st.sales_06_11, 0) AS sales_06_11,
            COALESCE(st.sales_11_14, 0) AS sales_11_14,
            COALESCE(st.sales_14_17, 0) AS sales_14_17,
            COALESCE(st.sales_17_21, 0) AS sales_17_21,
            COALESCE(st.sales_21_24, 0) AS sales_21_24,

            COALESCE(st.weekday_sales, 0) AS weekday_sales,
            COALESCE(st.weekend_sales, 0) AS weekend_sales,

            -- 유동인구 특성
            COALESCE(p.total_population, 0) AS total_population,
            COALESCE(p.male_population, 0) AS male_population,
            COALESCE(p.female_population, 0) AS female_population,

            COALESCE(p.age_10, 0) AS age_10,
            COALESCE(p.age_20, 0) AS age_20,
            COALESCE(p.age_30, 0) AS age_30,
            COALESCE(p.age_40, 0) AS age_40,
            COALESCE(p.age_50, 0) AS age_50,
            COALESCE(p.age_60_above, 0) AS age_60_above,

            COALESCE(p.population_00_06, 0) AS population_00_06,
            COALESCE(p.population_06_11, 0) AS population_06_11,
            COALESCE(p.population_11_14, 0) AS population_11_14,
            COALESCE(p.population_14_17, 0) AS population_14_17,
            COALESCE(p.population_17_21, 0) AS population_17_21,
            COALESCE(p.population_21_24, 0) AS population_21_24,

            COALESCE(p.mon_population, 0) AS mon_population,
            COALESCE(p.tue_population, 0) AS tue_population,
            COALESCE(p.wed_population, 0) AS wed_population,
            COALESCE(p.thu_population, 0) AS thu_population,
            COALESCE(p.fri_population, 0) AS fri_population,
            COALESCE(p.sat_population, 0) AS sat_population,
            COALESCE(p.sun_population, 0) AS sun_population,

            -- 행사 특성
            COALESCE(e.event_count, 0) AS event_count,

            CASE
                WHEN COALESCE(e.event_count, 0) > 0 THEN 1
                ELSE 0
            END AS is_event_day,

            -- 학교 특성
            COALESCE(sc.elementary_count, 0) AS elementary_count,
            COALESCE(sc.middle_count, 0) AS middle_count,
            COALESCE(sc.high_count, 0) AS high_count,
            COALESCE(sc.university_count, 0) AS university_count,
            COALESCE(sc.total_school_count, 0) AS total_school_count

        FROM subway_hourly_base AS d

        INNER JOIN subway_station AS s
            ON d.station_id = s.id

        LEFT JOIN holidays AS h
            ON d.use_date = h.holiday_date

        LEFT JOIN weather_processed AS w
            ON d.use_date = w.date

        LEFT JOIN subway_store_processed AS st
            ON d.station_id = st.station_id
           AND YEAR(d.use_date) = st.year
           AND QUARTER(d.use_date) = st.quarter

        LEFT JOIN subway_population_processed AS p
            ON d.station_id = p.station_id
           AND YEAR(d.use_date) = p.year
           AND QUARTER(d.use_date) = p.quarter

        LEFT JOIN event_daily AS e
            ON d.station_id = e.station_id
           AND d.use_date = e.event_date

        LEFT JOIN subway_school_processed AS sc
            ON d.station_id = sc.station_id

        WHERE s.station_name IN ({station_placeholders})

        ORDER BY
            d.use_date,
            d.station_id,
            d.hour
        """
    )

    params = {
        "start_date": start_date,
        "end_date": end_date,
    }

    params.update(
        {
            f"station_{index}": station_name
            for index, station_name in enumerate(target_stations)
        }
    )

    try:
        df = pd.read_sql(
            sql=sql,
            con=db_engine,
            params=params,
        )
    except Exception as error:
        raise RuntimeError(
            "시간대별 학습 데이터 조회 중 오류가 발생했습니다."
        ) from error

    if df.empty:
        print("조회된 시간대별 학습 데이터가 없습니다.")
        return df

    df["use_date"] = pd.to_datetime(
        df["use_date"],
        errors="coerce",
    )

    df = df.dropna(
        subset=[
            "use_date",
            "hour",
            "passenger_count",
            "station_id",
            "station_name",
        ]
    ).copy()

    df["hour"] = pd.to_numeric(
        df["hour"],
        errors="coerce",
    )

    df["passenger_count"] = pd.to_numeric(
        df["passenger_count"],
        errors="coerce",
    )

    df = df.dropna(
        subset=[
            "hour",
            "passenger_count",
        ]
    ).copy()

    df["hour"] = df["hour"].astype(int)

    df = (
        df[df["passenger_count"] > 0]
        .sort_values(
            by=[
                "use_date",
                "station_id",
                "hour",
            ]
        )
        .reset_index(drop=True)
    )

    duplicate_count = df.duplicated(
        subset=[
            "station_id",
            "use_date",
            "hour",
        ]
    ).sum()

    if duplicate_count > 0:
        raise ValueError(
            f"역·날짜·시간 중복 데이터가 {duplicate_count:,}행 있습니다. "
            "외부 테이블의 역·연도·분기 중복 여부를 확인하세요."
        )

    print(f"조회 완료: {len(df):,}행")
    print(
        "기간:",
        df["use_date"].min(),
        "~",
        df["use_date"].max(),
    )
    print(
        "역:",
        sorted(df["station_name"].unique()),
    )
    print(
        "시간:",
        df["hour"].min(),
        "~",
        df["hour"].max(),
    )

    return df


if __name__ == "__main__":
    training_df = load_training_data()

    print("\n데이터 크기:", training_df.shape)
    print("\n컬럼 목록:")
    print(training_df.columns.tolist())
    print("\n앞부분 데이터:")
    print(training_df.head())