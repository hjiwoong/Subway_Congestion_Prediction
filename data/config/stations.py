"""
지하철 프로젝트 공통 역 설정

관리 내용:
1. 프로젝트 대상 역
2. 지하철 승하차 CSV 역명 정규화
3. 상권명 → 역명 매핑
4. 학교 파일·행정구 → 역명 매핑
5. 체육시설 → 역명 매핑

역 ID, 노선, 위도, 경도는 subway_station 테이블을 기준으로 한다.
"""

from __future__ import annotations

from typing import Any

import pandas as pd
from sqlalchemy import select
from sqlalchemy.orm import Session

from models.models import SubwayStation


# =========================================================
# 1. 프로젝트 대상 역
# =========================================================

TARGET_STATIONS = [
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

TARGET_STATION_SET = set(TARGET_STATIONS)


# =========================================================
# 2. 지하철 승하차 CSV 역명 정규화
# =========================================================

SUBWAY_STATION_NAME_MAP = {
    "잠실": "잠실역",
    "잠실역": "잠실역",
    "잠실(송파구청)": "잠실역",

    "홍대입구": "홍대입구역",
    "홍대입구역": "홍대입구역",

    "강남": "강남역",
    "강남역": "강남역",

    "구로디지털단지": "구로디지털단지역",
    "구로디지털단지역": "구로디지털단지역",

    "신림": "신림역",
    "신림역": "신림역",

    "삼성": "삼성역",
    "삼성역": "삼성역",

    "성수": "성수역",
    "성수역": "성수역",

    "선릉": "선릉역",
    "선릉역": "선릉역",

    "을지로입구": "을지로입구역",
    "을지로입구역": "을지로입구역",

    "신도림": "신도림역",
    "신도림역": "신도림역",
}


def normalize_station_name(name: Any) -> str:
    """
    CSV 또는 DB의 역명을 프로젝트 표준 역명으로 변환한다.

    예:
    잠실(송파구청) -> 잠실역
    구로디지털단지 -> 구로디지털단지역
    """

    if name is None:
        return ""

    station_name = str(name).strip()

    if not station_name:
        return ""

    # 원본 이름 완전 일치
    mapped_name = SUBWAY_STATION_NAME_MAP.get(station_name)

    if mapped_name:
        return mapped_name

    # 괄호 안 부역명 제거
    station_name = station_name.split("(")[0].strip()

    mapped_name = SUBWAY_STATION_NAME_MAP.get(station_name)

    if mapped_name:
        return mapped_name

    if not station_name.endswith("역"):
        station_name += "역"

    return station_name


# =========================================================
# 3. 상권명 → 역명 매핑
# =========================================================
# insert_population.py
# insert_store.py
#
# 두 CSV에는 실제 역명 대신 '상권_코드_명'이 들어 있으므로
# 상권명을 대상 역으로 바꾸는 규칙은 필요하다.

STATION_AREA_KEYWORDS = {
    "잠실역": [
        "잠실역",
        "잠실 관광특구",
    ],
    "홍대입구역": [
        "홍대입구역",
        "홍대",
        "연남동",
        "서교동",
    ],
    "강남역": [
        "강남역",
    ],
    "구로디지털단지역": [
        "구로디지털단지역",
        "구로디지털단지",
    ],
    "신림역": [
        "신림역",
    ],
    "삼성역": [
        "삼성역",
        "코엑스",
        "무역센터",
    ],
    "성수역": [
        "성수역",
        "성수동카페거리",
        "성수역 골목형상점가",
    ],
    "선릉역": [
        "선릉역",
    ],
    "을지로입구역": [
        "을지로입구역",
        "을지로입구",
    ],
    "신도림역": [
        "신도림역",
    ],
}


def map_area_to_station(area_name: Any) -> str | None:
    """상권_코드_명을 대상 역명으로 변환한다."""

    if area_name is None:
        return None

    area_name = str(area_name).strip()

    if not area_name:
        return None

    for station_name, keywords in STATION_AREA_KEYWORDS.items():
        if any(keyword in area_name for keyword in keywords):
            return station_name

    return None


# =========================================================
# 4. 학교 파일 → 역 매핑
# =========================================================
# 학교 CSV가 역 단위가 아닌 자치구 단위이므로 필요하다.

SCHOOL_FILE_STATION_MAP = {
    "subway_songpa_school.csv": [
        "잠실역",
    ],
    "subway_mapo_school.csv": [
        "홍대입구역",
    ],
    "subway_gangnam_school.csv": [
        "강남역",
        "삼성역",
        "선릉역",
    ],
    "subway_seocho_school.csv": [
        "강남역",
    ],
    "subway_guro_school.csv": [
        "구로디지털단지역",
        "신도림역",
    ],
    "subway_gwanak_school.csv": [
        "신림역",
    ],
    "subway_seongdong_school.csv": [
        "성수역",
    ],
    "subway_junggu_school.csv": [
        "을지로입구역",
    ],
}


# =========================================================
# 5. 대학 행정구 → 역 매핑
# =========================================================

UNIVERSITY_DISTRICT_STATION_MAP = {
    "송파구": [
        "잠실역",
    ],
    "마포구": [
        "홍대입구역",
    ],
    "강남구": [
        "강남역",
        "삼성역",
        "선릉역",
    ],
    "서초구": [
        "강남역",
    ],
    "구로구": [
        "구로디지털단지역",
        "신도림역",
    ],
    "관악구": [
        "신림역",
    ],
    "성동구": [
        "성수역",
    ],
    "중구": [
        "을지로입구역",
    ],
}


# =========================================================
# 6. 체육시설 → 역 매핑
# =========================================================

SPORTS_STATION_MAP = {
    "잠실야구장": "잠실역",
    "잠실실내체육관": "잠실역",
    "잠실종합운동장": "잠실역",
    "올림픽주경기장": "잠실역",
    "잠실보조경기장": "잠실역",
    "잠실종합운동장 광장": "잠실역",
}


# =========================================================
# 7. DB 역 정보 조회
# =========================================================

def get_target_stations(
    session: Session,
) -> list[SubwayStation]:
    """
    subway_station 테이블에서 대상 역을 조회한다.
    DB 역명을 정규화한 후 TARGET_STATIONS와 비교한다.
    """

    all_stations = session.execute(
        select(SubwayStation)
    ).scalars().all()

    stations = [
        station
        for station in all_stations
        if normalize_station_name(
            station.station_name
        ) in TARGET_STATION_SET
    ]

    found_names = {
        normalize_station_name(
            station.station_name
        )
        for station in stations
    }

    missing_names = (
        TARGET_STATION_SET - found_names
    )

    if missing_names:
        raise ValueError(
            "subway_station 테이블에 없는 대상 역: "
            + ", ".join(sorted(missing_names))
        )

    return stations


def get_station_id_map(
    session: Session,
) -> dict[str, int]:
    """
    표준 역명 → subway_station.id 딕셔너리 반환

    예:
    {
        "강남역": 1,
        "잠실역": 2,
    }
    """

    stations = get_target_stations(session)

    return {
        normalize_station_name(
            station.station_name
        ): station.id
        for station in stations
    }


def get_station_dataframe(
    session: Session,
) -> pd.DataFrame:
    """
    대상 역의 ID·역명·노선·좌표를 DataFrame으로 반환한다.
    """

    stations = get_target_stations(session)

    return pd.DataFrame([
        {
            "station_id": station.id,
            "station_name": normalize_station_name(
                station.station_name
            ),
            "line": station.line,
            "lat": station.lat,
            "lng": station.lng,
        }
        for station in stations
    ])