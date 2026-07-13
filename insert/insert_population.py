import sys
import os
from pathlib import Path

import pandas as pd
from sqlalchemy import select
from sqlalchemy.dialects.mysql import insert

# 프로젝트 루트를 Python 경로에 추가
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db_connection import SessionFactory
from models.models import SubwayPopulationProcessed, SubwayStation


# 현재 파일 위치를 기준으로 프로젝트 루트 계산
CURRENT_DIR = Path(__file__).resolve().parent
BASE_DIR = CURRENT_DIR.parents[1]

CSV_PATH = (
    BASE_DIR
    / "data"
    / "raw"
    / "subway_population.csv"
)


# 서울시 상권명 → DB 지하철역명
STATION_AREA_MAP = {
    # 홍대입구역
    "홍대입구역 3번": "홍대입구역",
    "홍대입구역(홍대)": "홍대입구역",
    "홍대 걷고싶은 거리": "홍대입구역",
    "연남동(홍대)": "홍대입구역",
    "서교동(홍대)": "홍대입구역",

    # 잠실역
    "잠실역": "잠실역",
    "잠실 관광특구": "잠실역",

    # 성수역
    "성수역": "성수역",
    "성수역 골목형상점가": "성수역",
    "성수동카페거리": "성수역",

    # 동대문역사문화공원역
    "동대문역사문화공원역": "동역사역",
    "동대문역사문화공원역 5번": "동역사역",
    "동대문패션타운 관광특구": "동역사역",

    # 강남역
    "강남역": "강남역",
}


def normalize_station_name(name: str) -> str:
    """DB 지하철역 이름을 매칭 가능한 형태로 통일한다."""

    name = str(name).strip()
    name = name.split("(")[0].strip()

    if name == "동대문역사문화공원":
        return "동역사역"

    if not name.endswith("역"):
        name += "역"

    return name


def load_population_data(file_path: Path) -> pd.DataFrame | None:
    """상권 단위 유동인구 CSV를 읽고 5개 대상 역 데이터로 정제한다."""

    if not file_path.exists():
        print(f"{file_path.name} 파일이 존재하지 않음")
        return None

    try:
        df = pd.read_csv(file_path, encoding="cp949")
    except Exception as e:
        print(f"{file_path.name} 로드 실패: {e}")
        return None

    df.columns = df.columns.str.strip()

    required_columns = [
        "기준_년분기_코드",
        "상권_코드_명",
        "총_유동인구_수",
        "남성_유동인구_수",
        "여성_유동인구_수",
        "연령대_10_유동인구_수",
        "연령대_20_유동인구_수",
        "연령대_30_유동인구_수",
        "연령대_40_유동인구_수",
        "연령대_50_유동인구_수",
        "연령대_60_이상_유동인구_수",
        "시간대_00_06_유동인구_수",
        "시간대_06_11_유동인구_수",
        "시간대_11_14_유동인구_수",
        "시간대_14_17_유동인구_수",
        "시간대_17_21_유동인구_수",
        "시간대_21_24_유동인구_수",
        "월요일_유동인구_수",
        "화요일_유동인구_수",
        "수요일_유동인구_수",
        "목요일_유동인구_수",
        "금요일_유동인구_수",
        "토요일_유동인구_수",
        "일요일_유동인구_수",
    ]

    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        print(f"필수 컬럼 누락: {missing_columns}")
        return None

    # 현재 프로젝트에서 사용하는 5개 역 주변 상권만 선택
    df = df[
        df["상권_코드_명"].isin(STATION_AREA_MAP.keys())
    ].copy()

    if df.empty:
        print("대상 상권 데이터가 없음")
        return None

    # 상권명을 DB 역명으로 변환
    df["station_name"] = df["상권_코드_명"].map(
        STATION_AREA_MAP
    )

    # 2022~2025 데이터만 사용
    df["quarter_code"] = pd.to_numeric(
        df["기준_년분기_코드"],
        errors="coerce",
    )

    df = df.dropna(subset=["quarter_code"])
    df["quarter_code"] = df["quarter_code"].astype(int)

    df["year"] = (
        df["quarter_code"]
        .astype(str)
        .str[:4]
        .astype(int)
    )

    df["quarter"] = (
        df["quarter_code"]
        .astype(str)
        .str[-1]
        .astype(int)
    )

    df = df[
        (df["year"] >= 2022)
        & (df["year"] <= 2025)
    ].copy()

    column_mapping = {
        "총_유동인구_수": "total_population",
        "남성_유동인구_수": "male_population",
        "여성_유동인구_수": "female_population",
        "연령대_10_유동인구_수": "age_10",
        "연령대_20_유동인구_수": "age_20",
        "연령대_30_유동인구_수": "age_30",
        "연령대_40_유동인구_수": "age_40",
        "연령대_50_유동인구_수": "age_50",
        "연령대_60_이상_유동인구_수": "age_60_above",
        "시간대_00_06_유동인구_수": "population_00_06",
        "시간대_06_11_유동인구_수": "population_06_11",
        "시간대_11_14_유동인구_수": "population_11_14",
        "시간대_14_17_유동인구_수": "population_14_17",
        "시간대_17_21_유동인구_수": "population_17_21",
        "시간대_21_24_유동인구_수": "population_21_24",
        "월요일_유동인구_수": "mon_population",
        "화요일_유동인구_수": "tue_population",
        "수요일_유동인구_수": "wed_population",
        "목요일_유동인구_수": "thu_population",
        "금요일_유동인구_수": "fri_population",
        "토요일_유동인구_수": "sat_population",
        "일요일_유동인구_수": "sun_population",
    }

    df = df.rename(columns=column_mapping)

    numeric_columns = list(column_mapping.values())

    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce",
        ).fillna(0)

    # 같은 역으로 연결되는 여러 상권을 연도·분기별로 합산
    df = df.groupby(
        [
            "year",
            "quarter",
            "station_name",
        ],
        as_index=False,
    )[numeric_columns].sum()

    df = df.sort_values(
        by=["year", "quarter", "station_name"]
    ).reset_index(drop=True)

    print(
        f"{file_path.name} 정제 완료: "
        f"{len(df):,}개 역·분기 데이터"
    )

    return df


def insert_population():
    population_df = load_population_data(CSV_PATH)

    if population_df is None or population_df.empty:
        print("적재할 유동인구 데이터가 없음")
        return

    with SessionFactory() as session:
        stations = session.execute(
            select(SubwayStation)
        ).scalars().all()

        station_map = {
            normalize_station_name(station.station_name): station.id
            for station in stations
        }

        print(f"[DEBUG] DB 역 개수: {len(station_map)}")

        db_rows = []

        for _, row in population_df.iterrows():
            station_name = row["station_name"]
            station_id = station_map.get(station_name)

            if not station_id:
                print(
                    f"[역 매칭 실패] "
                    f"변환 후 역명={station_name}"
                )
                continue

            db_rows.append({
                "year": int(row["year"]),
                "quarter": int(row["quarter"]),
                "station_id": int(station_id),

                "total_population": int(row["total_population"]),
                "male_population": int(row["male_population"]),
                "female_population": int(row["female_population"]),

                "age_10": int(row["age_10"]),
                "age_20": int(row["age_20"]),
                "age_30": int(row["age_30"]),
                "age_40": int(row["age_40"]),
                "age_50": int(row["age_50"]),
                "age_60_above": int(row["age_60_above"]),

                "population_00_06": int(row["population_00_06"]),
                "population_06_11": int(row["population_06_11"]),
                "population_11_14": int(row["population_11_14"]),
                "population_14_17": int(row["population_14_17"]),
                "population_17_21": int(row["population_17_21"]),
                "population_21_24": int(row["population_21_24"]),

                "mon_population": int(row["mon_population"]),
                "tue_population": int(row["tue_population"]),
                "wed_population": int(row["wed_population"]),
                "thu_population": int(row["thu_population"]),
                "fri_population": int(row["fri_population"]),
                "sat_population": int(row["sat_population"]),
                "sun_population": int(row["sun_population"]),
            })

        if not db_rows:
            print("DB에 적재할 데이터가 없음")
            return

        stmt = insert(
            SubwayPopulationProcessed
        ).values(db_rows)

        stmt = stmt.prefix_with("IGNORE")

        result = session.execute(stmt)
        session.commit()

        inserted = result.rowcount
        skipped = len(db_rows) - inserted

        print(
            f"\n완료: {inserted:,}개 삽입 / "
            f"{skipped:,}개 중복 스킵"
        )


if __name__ == "__main__":
    print("상권 유동인구 데이터 DB 적재(2022~2025년)")
    insert_population()