"""
FastAPI 서비스용 1시간 단위 지하철 예측 원본 데이터 조회 모듈

현재 models.py의 실제 테이블 구조에 맞춘 버전입니다.

사용 테이블
- subway_station
- holidays
- weather_processed
- subway_store_processed
- subway_population_processed
- event
- subway_school_processed

역할
1. station_id와 예측 날짜를 입력받는다.
2. 06시~23시까지 1시간 단위 행 18개를 생성한다.
3. 예측에 필요한 외부 데이터를 DB에서 조회한다.
4. preprocess.py가 사용할 원본 DataFrame을 반환한다.

주의
- subway_store_processed는 업종(service_name)별 여러 행이 존재하므로
  선택된 연·분기의 매출 컬럼을 SUM으로 집계한다.
- 상권 및 유동인구 데이터는 예측 연·분기 이하에서 가장 최근 분기를 사용한다.
- 시간 구간별 매출·유동인구는 여기서 1시간 단위로 나누지 않는다.
  preprocess.py가 hour 값에 맞춰 해당 구간 컬럼을 선택한다.
"""

from __future__ import annotations

from datetime import date
from typing import Any

import pandas as pd
from sqlalchemy import text
from sqlalchemy.orm import Session


# 현재 지하철 원본 데이터와 학습 범위에 맞춘 예측 시간
PREDICTION_HOURS = list(range(6, 24))


def _read_one(
    session: Session,
    sql: str,
    params: dict[str, Any],
) -> dict[str, Any]:
    """SQL 조회 결과의 첫 행을 dict로 반환한다."""
    row = (
        session.execute(
            text(sql),
            params,
        )
        .mappings()
        .first()
    )

    return dict(row) if row is not None else {}


def _validate_prediction_hours(
    hours: list[int],
) -> list[int]:
    """예측 시간 목록을 검증하고 중복을 제거해 정렬한다."""

    if not hours:
        raise ValueError("예측 시간 목록이 비어 있습니다.")

    invalid_hours = [
        hour
        for hour in hours
        if not isinstance(hour, int)
        or hour < 0
        or hour > 23
    ]

    if invalid_hours:
        raise ValueError(
            "예측 시간은 0~23 사이의 정수여야 합니다. "
            f"잘못된 값: {invalid_hours}"
        )

    return sorted(set(hours))


def _get_latest_year_quarter(
    session: Session,
    table_name: str,
    station_id: int,
    target_year: int,
    target_quarter: int,
) -> tuple[int, int] | None:
    """
    대상 연·분기 이하에서 해당 역의 가장 최근 연·분기를 찾는다.

    table_name은 내부 상수로만 전달하며 사용자 입력을 직접 받지 않는다.
    """

    allowed_tables = {
        "subway_store_processed",
        "subway_population_processed",
    }

    if table_name not in allowed_tables:
        raise ValueError(
            f"허용되지 않은 테이블입니다: {table_name}"
        )

    row = _read_one(
        session=session,
        sql=f"""
            SELECT
                year,
                quarter
            FROM {table_name}
            WHERE station_id = :station_id
              AND (
                    year < :target_year
                    OR (
                        year = :target_year
                        AND quarter <= :target_quarter
                    )
              )
            ORDER BY
                year DESC,
                quarter DESC
            LIMIT 1
        """,
        params={
            "station_id": station_id,
            "target_year": target_year,
            "target_quarter": target_quarter,
        },
    )

    if not row:
        return None

    return int(row["year"]), int(row["quarter"])


def load_prediction_data(
    session: Session,
    station_id: int,
    predict_date: date,
    hours: list[int] | None = None,
) -> pd.DataFrame:
    """
    특정 역과 날짜에 대한 1시간 단위 예측 원본 데이터를 생성한다.

    기본값은 06시부터 23시까지 총 18행이다.
    """

    prediction_hours = _validate_prediction_hours(
        PREDICTION_HOURS if hours is None else hours
    )

    if station_id <= 0:
        raise ValueError("station_id는 1 이상이어야 합니다.")

    target_year = predict_date.year
    target_quarter = ((predict_date.month - 1) // 3) + 1

    # =====================================================
    # 1. 역 정보
    # =====================================================
    station = _read_one(
        session=session,
        sql="""
            SELECT
                id AS station_id,
                station_name
            FROM subway_station
            WHERE id = :station_id
            LIMIT 1
        """,
        params={"station_id": station_id},
    )

    if not station:
        raise LookupError("지하철역을 찾을 수 없습니다.")

    # =====================================================
    # 2. 공휴일
    # =====================================================
    holiday = _read_one(
        session=session,
        sql="""
            SELECT
                1 AS is_holiday
            FROM holidays
            WHERE holiday_date = :predict_date
            LIMIT 1
        """,
        params={"predict_date": predict_date},
    )

    # =====================================================
    # 3. 날씨
    # =====================================================
    weather = _read_one(
        session=session,
        sql="""
            SELECT
                COALESCE(temp, 0) AS temp,
                COALESCE(rainfall, 0) AS rainfall,
                COALESCE(wind_speed, 0) AS wind_speed,
                COALESCE(humid, 0) AS humid,
                COALESCE(snowfall, 0) AS snowfall
            FROM weather_processed
            WHERE date = :predict_date
            LIMIT 1
        """,
        params={"predict_date": predict_date},
    )

    # =====================================================
    # 4. 상권 매출
    # service_name별 여러 행을 합산해야 한다.
    # =====================================================
    store = {}

    store_period = _get_latest_year_quarter(
        session=session,
        table_name="subway_store_processed",
        station_id=station_id,
        target_year=target_year,
        target_quarter=target_quarter,
    )

    if store_period is not None:
        store_year, store_quarter = store_period

        store = _read_one(
            session=session,
            sql="""
                SELECT
                    COALESCE(SUM(mon_sales), 0) AS mon_sales,
                    COALESCE(SUM(tue_sales), 0) AS tue_sales,
                    COALESCE(SUM(wed_sales), 0) AS wed_sales,
                    COALESCE(SUM(thu_sales), 0) AS thu_sales,
                    COALESCE(SUM(fri_sales), 0) AS fri_sales,
                    COALESCE(SUM(sat_sales), 0) AS sat_sales,
                    COALESCE(SUM(sun_sales), 0) AS sun_sales,

                    COALESCE(SUM(sales_00_06), 0) AS sales_00_06,
                    COALESCE(SUM(sales_06_11), 0) AS sales_06_11,
                    COALESCE(SUM(sales_11_14), 0) AS sales_11_14,
                    COALESCE(SUM(sales_14_17), 0) AS sales_14_17,
                    COALESCE(SUM(sales_17_21), 0) AS sales_17_21,
                    COALESCE(SUM(sales_21_24), 0) AS sales_21_24,

                    COALESCE(SUM(weekday_sales), 0) AS weekday_sales,
                    COALESCE(SUM(weekend_sales), 0) AS weekend_sales
                FROM subway_store_processed
                WHERE station_id = :station_id
                  AND year = :store_year
                  AND quarter = :store_quarter
            """,
            params={
                "station_id": station_id,
                "store_year": store_year,
                "store_quarter": store_quarter,
            },
        )

    # =====================================================
    # 5. 유동인구
    # 역·연·분기당 한 행이므로 그대로 조회한다.
    # =====================================================
    population = {}

    population_period = _get_latest_year_quarter(
        session=session,
        table_name="subway_population_processed",
        station_id=station_id,
        target_year=target_year,
        target_quarter=target_quarter,
    )

    if population_period is not None:
        population_year, population_quarter = population_period

        population = _read_one(
            session=session,
            sql="""
                SELECT
                    COALESCE(total_population, 0)
                        AS total_population,
                    COALESCE(male_population, 0)
                        AS male_population,
                    COALESCE(female_population, 0)
                        AS female_population,

                    COALESCE(age_10, 0) AS age_10,
                    COALESCE(age_20, 0) AS age_20,
                    COALESCE(age_30, 0) AS age_30,
                    COALESCE(age_40, 0) AS age_40,
                    COALESCE(age_50, 0) AS age_50,
                    COALESCE(age_60_above, 0)
                        AS age_60_above,

                    COALESCE(population_00_06, 0)
                        AS population_00_06,
                    COALESCE(population_06_11, 0)
                        AS population_06_11,
                    COALESCE(population_11_14, 0)
                        AS population_11_14,
                    COALESCE(population_14_17, 0)
                        AS population_14_17,
                    COALESCE(population_17_21, 0)
                        AS population_17_21,
                    COALESCE(population_21_24, 0)
                        AS population_21_24,

                    COALESCE(mon_population, 0)
                        AS mon_population,
                    COALESCE(tue_population, 0)
                        AS tue_population,
                    COALESCE(wed_population, 0)
                        AS wed_population,
                    COALESCE(thu_population, 0)
                        AS thu_population,
                    COALESCE(fri_population, 0)
                        AS fri_population,
                    COALESCE(sat_population, 0)
                        AS sat_population,
                    COALESCE(sun_population, 0)
                        AS sun_population
                FROM subway_population_processed
                WHERE station_id = :station_id
                  AND year = :population_year
                  AND quarter = :population_quarter
                LIMIT 1
            """,
            params={
                "station_id": station_id,
                "population_year": population_year,
                "population_quarter": population_quarter,
            },
        )

    # =====================================================
    # 6. 행사
    # 행사 기간에 예측 날짜가 포함되는 모든 행의 event_count 합계
    # =====================================================
    event = _read_one(
        session=session,
        sql="""
            SELECT
                COALESCE(SUM(event_count), 0) AS event_count
            FROM event
            WHERE station_id = :station_id
              AND start_date <= :predict_date
              AND (
                    end_date IS NULL
                    OR end_date >= :predict_date
              )
        """,
        params={
            "station_id": station_id,
            "predict_date": predict_date,
        },
    )

    # =====================================================
    # 7. 학교
    # =====================================================
    school = _read_one(
        session=session,
        sql="""
            SELECT
                COALESCE(elementary_count, 0)
                    AS elementary_count,
                COALESCE(middle_count, 0)
                    AS middle_count,
                COALESCE(high_count, 0)
                    AS high_count,
                COALESCE(university_count, 0)
                    AS university_count,
                COALESCE(total_school_count, 0)
                    AS total_school_count
            FROM subway_school_processed
            WHERE station_id = :station_id
            LIMIT 1
        """,
        params={"station_id": station_id},
    )

    # =====================================================
    # 기본값
    # =====================================================
    weather_defaults = {
        "temp": 0,
        "rainfall": 0,
        "wind_speed": 0,
        "humid": 0,
        "snowfall": 0,
    }

    store_defaults = {
        "mon_sales": 0,
        "tue_sales": 0,
        "wed_sales": 0,
        "thu_sales": 0,
        "fri_sales": 0,
        "sat_sales": 0,
        "sun_sales": 0,
        "sales_00_06": 0,
        "sales_06_11": 0,
        "sales_11_14": 0,
        "sales_14_17": 0,
        "sales_17_21": 0,
        "sales_21_24": 0,
        "weekday_sales": 0,
        "weekend_sales": 0,
    }

    population_defaults = {
        "total_population": 0,
        "male_population": 0,
        "female_population": 0,
        "age_10": 0,
        "age_20": 0,
        "age_30": 0,
        "age_40": 0,
        "age_50": 0,
        "age_60_above": 0,
        "population_00_06": 0,
        "population_06_11": 0,
        "population_11_14": 0,
        "population_14_17": 0,
        "population_17_21": 0,
        "population_21_24": 0,
        "mon_population": 0,
        "tue_population": 0,
        "wed_population": 0,
        "thu_population": 0,
        "fri_population": 0,
        "sat_population": 0,
        "sun_population": 0,
    }

    school_defaults = {
        "elementary_count": 0,
        "middle_count": 0,
        "high_count": 0,
        "university_count": 0,
        "total_school_count": 0,
    }

    # =====================================================
    # 1시간 단위 입력 행 생성
    # =====================================================
    event_count = int(event.get("event_count", 0) or 0)

    base_row = {
        "station_id": int(station["station_id"]),
        "station_name": str(station["station_name"]),
        "use_date": predict_date,
        "is_holiday": int(
            holiday.get("is_holiday", 0) or 0
        ),
        **weather_defaults,
        **weather,
        **store_defaults,
        **store,
        **population_defaults,
        **population,
        "event_count": event_count,
        "is_event_day": int(event_count > 0),
        **school_defaults,
        **school,
    }

    rows = [
        {
            **base_row,
            "hour": hour,
        }
        for hour in prediction_hours
    ]

    result = pd.DataFrame(rows)

    # =====================================================
    # 기본 자료형 및 중복 검증
    # =====================================================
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

    result = (
        result
        .sort_values("hour")
        .reset_index(drop=True)
    )

    duplicate_mask = result.duplicated(
        subset=[
            "station_id",
            "use_date",
            "hour",
        ],
    )

    if duplicate_mask.any():
        raise ValueError(
            "예측 데이터에 역·날짜·시간 중복이 있습니다."
        )

    if len(result) != len(prediction_hours):
        raise ValueError(
            "생성된 예측 행 개수가 요청한 시간 개수와 다릅니다."
        )

    return result