import sys
import os

import pandas as pd
from sqlalchemy import select

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db_connection import SessionFactory
from models.models import SubwayStation
from pathlib import Path


CSV_PATH = (
    Path(__file__).resolve().parent.parent
    / "raw"
    / "subway_coord.csv"
)


def normalize_station_name(name: str) -> str:
    """CSV 역명을 DB 저장용 역명으로 통일"""
    name = str(name).strip()

    station_name_map = {
        "잠실(송파구청)": "잠실역",
        "삼성(무역센터)": "삼성역",
        "삼성(무역센터)역": "삼성역",
    }

    if name in station_name_map:
        return station_name_map[name]

    if not name.endswith("역"):
        name += "역"

    return name


def read_csv_file():
    """공공데이터 CSV 읽기"""
    try:
        return pd.read_csv(CSV_PATH, encoding="cp949")
    except UnicodeDecodeError:
        return pd.read_csv(CSV_PATH, encoding="euc-kr")


def insert_subway_info():
    df = read_csv_file()

    inserted = 0
    updated = 0
    skipped = 0

    with SessionFactory() as session:
        for _, row in df.iterrows():
            line = str(row["선명"]).strip()

            if line != "2호선":
                skipped += 1
                continue

            station_name = normalize_station_name(row["역명"])
            lat = float(row["위도"])
            lng = float(row["경도"])

            exists = session.scalar(
                select(SubwayStation).where(
                    SubwayStation.station_name == station_name,
                    SubwayStation.line == line,
                )
            )

            if exists:
                exists.lat = lat
                exists.lng = lng
                updated += 1
                continue

            session.add(
                SubwayStation(
                    station_name=station_name,
                    line=line,
                    lat=lat,
                    lng=lng,
                )
            )
            inserted += 1

        session.commit()

    print(
        f"subway_station 저장 완료 : "
        f"삽입 {inserted}개 / 업데이트 {updated}개 / 제외 {skipped}개"
    )

if __name__ == "__main__":
    print("2호선 지하철역 기본 정보 삽입")
    insert_subway_info()