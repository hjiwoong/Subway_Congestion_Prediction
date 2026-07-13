import sys
import os

# 프로젝트 루트를 Python import 경로에 추가
sys.path.append(
    os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )
)

import pandas as pd

from datetime import datetime
from collections import defaultdict

from sqlalchemy import select
from sqlalchemy.dialects.mysql import insert

from database.db_connection import SessionFactory
from models.models import SubwayStation, SubwayHourly
from pathlib import Path

# CSV 파일 경로
CURRENT_DIR = Path(__file__).resolve().parent
BASE_DIR = CURRENT_DIR.parents[1]

CSV_FILES = [
    BASE_DIR / "data" / "raw" / "subway_hourly" / "subway_2022.csv",
    BASE_DIR / "data" / "raw" / "subway_hourly" / "subway_2023.csv",
    BASE_DIR / "data" / "raw" / "subway_hourly" / "subway_2024.csv",
    BASE_DIR / "data" / "raw" / "subway_hourly" / "subway_2025.csv",
]


def normalize_station_name(name: str) -> str:
    """
    지하철역 이름을 DB 역명 형식으로 통일
    """

    name = str(name).strip()

    # 괄호 안 부역명 제거
    name = name.split("(")[0].strip()

    if name == "동대문역사문화공원":
        name = "동역사역"

    elif not name.endswith("역"):
        name += "역"

    return name


def parse_use_date(date_value):
    """
    CSV 날짜 데이터를 date 객체로 변환
    """

    date_str = str(date_value).strip()

    for fmt in ("%Y-%m-%d", "%Y%m%d"):

        try:
            return datetime.strptime(
                date_str,
                fmt
            ).date()

        except ValueError:
            pass

    raise ValueError(
        f"날짜 형식 오류: {date_str}"
    )


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    연도별로 다른 CSV 컬럼명을 공통 컬럼명으로 변경
    """

    column_map = {

        # 날짜
        "수송일자": "use_date",
        "날짜": "use_date",

        # 호선
        "호선": "line",

        # 역명
        "역명": "station_name",

        # 승하차 구분
        "승하차구분": "type",
        "구분": "type",

        # 시간대
        "06시이전": "hour_05",
        "06시 이전": "hour_05",

        "06-07시간대": "hour_06",
        "06시-07시": "hour_06",

        "07-08시간대": "hour_07",
        "07시-08시": "hour_07",

        "08-09시간대": "hour_08",
        "08시-09시": "hour_08",

        "09-10시간대": "hour_09",
        "09시-10시": "hour_09",

        "10-11시간대": "hour_10",
        "10시-11시": "hour_10",

        "11-12시간대": "hour_11",
        "11시-12시": "hour_11",

        "12-13시간대": "hour_12",
        "12시-13시": "hour_12",

        "13-14시간대": "hour_13",
        "13시-14시": "hour_13",

        "14-15시간대": "hour_14",
        "14시-15시": "hour_14",

        "15-16시간대": "hour_15",
        "15시-16시": "hour_15",

        "16-17시간대": "hour_16",
        "16시-17시": "hour_16",

        "17-18시간대": "hour_17",
        "17시-18시": "hour_17",

        "18-19시간대": "hour_18",
        "18시-19시": "hour_18",

        "19-20시간대": "hour_19",
        "19시-20시": "hour_19",

        "20-21시간대": "hour_20",
        "20시-21시": "hour_20",

        "21-22시간대": "hour_21",
        "21시-22시": "hour_21",

        "22-23시간대": "hour_22",
        "22시-23시": "hour_22",

        "23-24시간대": "hour_23",
        "23시-24시": "hour_23",

        "24시이후": "hour_24",
        "24시 이후": "hour_24",
    }

    return df.rename(columns=column_map)


def csv_to_hourly(
    df: pd.DataFrame,
    station_map: dict
) -> dict:
    """
    CSV 데이터를 시간대별 승하차 데이터로 변환

    승차 + 하차 데이터를 합산
    """

    hourly = defaultdict(int)

    time_columns = {
        "hour_05": 5,
        "hour_06": 6,
        "hour_07": 7,
        "hour_08": 8,
        "hour_09": 9,
        "hour_10": 10,
        "hour_11": 11,
        "hour_12": 12,
        "hour_13": 13,
        "hour_14": 14,
        "hour_15": 15,
        "hour_16": 16,
        "hour_17": 17,
        "hour_18": 18,
        "hour_19": 19,
        "hour_20": 20,
        "hour_21": 21,
        "hour_22": 22,
        "hour_23": 23,
        "hour_24": 24,
    }

    for _, row in df.iterrows():

        # 호선 확인
        line = str(row["line"]).strip()

        # 2022 CSV는 2
        # 나머지는 2호선 형태
        if line not in ("2", "2호선"):
            continue

        station_name = normalize_station_name(
            row["station_name"]
        )

        station_id = station_map.get(
            station_name
        )

        if not station_id:

            print(
                f"[역 매칭 실패] "
                f"CSV역명={row['station_name']} / "
                f"변환후={station_name}"
            )

            continue

        try:

            use_date = parse_use_date(
                row["use_date"]
            )

            for column, hour in time_columns.items():

                value = row.get(column, 0)

                # NaN 처리
                if pd.isna(value):
                    passenger_count = 0

                else:
                    passenger_count = int(
                        float(
                            str(value)
                            .replace(",", "")
                            .strip()
                            or 0
                        )
                    )

                hourly[
                    (
                        station_id,
                        use_date,
                        hour
                    )
                ] += passenger_count

        except (ValueError, TypeError) as e:

            print(
                f"[변환 오류] "
                f"날짜={row['use_date']} / "
                f"오류={e}"
            )

    return hourly


def insert_hourly(
    hourly: dict,
    session
) -> tuple:
    """
    시간대별 데이터를 DB에 INSERT
    """

    rows = []

    for (
        station_id,
        use_date,
        hour
    ), passenger_count in hourly.items():

        rows.append({
            "station_id": station_id,
            "use_date": use_date,
            "hour": hour,
            "passenger_count": passenger_count,
        })

    if not rows:
        return 0, 0

    stmt = insert(
        SubwayHourly
    ).values(rows)

    # 중복 데이터 무시
    stmt = stmt.prefix_with("IGNORE")

    result = session.execute(stmt)

    inserted = result.rowcount

    skipped = len(rows) - inserted

    return inserted, skipped


def collect():

    print(
        "CSV → 지하철 시간대별 승하차 데이터 저장 시작"
    )

    total_inserted = 0
    total_skipped = 0

    with SessionFactory() as session:

        # DB 지하철역 조회
        stations = session.execute(
            select(SubwayStation)
        ).scalars().all()

        station_map = {
            normalize_station_name(
                station.station_name
            ): station.id

            for station in stations
        }

        print(
            f"[DEBUG] DB 역 개수: "
            f"{len(station_map)}"
        )

        # CSV 파일 순차 처리
        for csv_file in CSV_FILES:

            print(
                f"\nCSV 처리 시작: "
                f"{csv_file}"
            )

            # 서울시 CSV는 CP949 인코딩
            df = pd.read_csv(
                csv_file,
                encoding="cp949"
            )

            df = pd.read_csv(
                csv_file,
                encoding="cp949",
                low_memory=False,
            )

            print(
                f"원본 데이터: "
                f"{len(df):,}건"
            )

            # 컬럼명 통일
            df = normalize_columns(df)

            # 시간대 데이터 변환
            hourly = csv_to_hourly(
                df,
                station_map
            )

            print(
                f"변환 데이터: "
                f"{len(hourly):,}건"
            )

            # DB 저장
            inserted, skipped = insert_hourly(
                hourly,
                session
            )

            session.commit()

            total_inserted += inserted
            total_skipped += skipped

            print(
                f"삽입 {inserted:,}건 / "
                f"스킵 {skipped:,}건"
            )

    print(
        f"\n전체 저장 완료!"
    )

    print(
        f"삽입 {total_inserted:,}건 / "
        f"스킵 {total_skipped:,}건"
    )


if __name__ == "__main__":
    collect()
