import sys
import os
from math import radians, sin, cos, sqrt, atan2
from pathlib import Path

import pandas as pd
from sqlalchemy import select

# 프로젝트 루트를 Python 경로에 추가
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db_connection import SessionFactory
from models.models import Event, SubwayStation
from sqlalchemy.dialects.mysql import insert


# =====================
# 1. 프로젝트 경로
# =====================

CURRENT_DIR = Path(__file__).resolve().parent
BASE_DIR = CURRENT_DIR.parents[1]

RAW_DIR = BASE_DIR / "data" / "raw" / "events"

CULTURE_PATH = RAW_DIR / "subway_culture.csv"
SPORTS_PATH = RAW_DIR / "subway_sports.csv"

TARGET_STATIONS = {
    "강남역",
    "홍대입구역",
    "잠실역",
    "성수역",
    "동역사역",
}

# 문화행사는 역 반경 1km 이내만 사용
MAX_DISTANCE_KM = 1.0

# 체육시설은 시설명을 기준으로 직접 잠실역에 연결
SPORTS_STATION_MAP = {
    "잠실야구장": "잠실역",
    "잠실실내체육관": "잠실역",
    "잠실종합운동장": "잠실역",
    "올림픽주경기장": "잠실역",
    "잠실보조경기장": "잠실역",
    "잠실종합운동장 광장": "잠실역",
}


def normalize_station_name(name: str) -> str:
    """DB 역명을 현재 프로젝트에서 사용하는 이름으로 통일한다."""

    name = str(name).strip()
    name = name.split("(")[0].strip()

    if name in {
        "동대문역사문화공원",
        "동대문역사문화공원역",
    }:
        return "동역사역"

    if not name.endswith("역"):
        name += "역"

    return name


def haversine_km(
    lat1: float,
    lng1: float,
    lat2: float,
    lng2: float,
) -> float:
    """두 위·경도 사이의 직선거리를 km 단위로 계산한다."""

    earth_radius = 6371.0

    lat1_rad = radians(lat1)
    lng1_rad = radians(lng1)
    lat2_rad = radians(lat2)
    lng2_rad = radians(lng2)

    delta_lat = lat2_rad - lat1_rad
    delta_lng = lng2_rad - lng1_rad

    a = (
        sin(delta_lat / 2) ** 2
        + cos(lat1_rad)
        * cos(lat2_rad)
        * sin(delta_lng / 2) ** 2
    )

    c = 2 * atan2(sqrt(a), sqrt(1 - a))

    return earth_radius * c


def read_csv(file_path: Path) -> pd.DataFrame | None:
    """CP949 CSV를 안전하게 읽는다."""

    if not file_path.exists():
        print(f"[파일 없음] {file_path}")
        return None

    try:
        return pd.read_csv(
            file_path,
            encoding="cp949",
            encoding_errors="ignore",
        )

    except Exception as e:
        print(f"[로드 실패] {file_path.name}: {e}")
        return None


def load_target_stations(session) -> tuple[dict, dict]:
    """
    DB에서 현재 프로젝트 대상 5개 역의 ID와 위·경도를 가져온다.

    반환값:
    - station_id_map: 역명 → station_id
    - station_coordinate_map: 역명 → (위도, 경도)
    """

    stations = session.execute(
        select(SubwayStation)
    ).scalars().all()

    station_id_map = {}
    station_coordinate_map = {}

    for station in stations:
        station_name = normalize_station_name(
            station.station_name
        )

        if station_name not in TARGET_STATIONS:
            continue

        station_id_map[station_name] = station.id
        station_coordinate_map[station_name] = (
            float(station.lat),
            float(station.lng),
        )

    missing_stations = (
        TARGET_STATIONS
        - set(station_coordinate_map.keys())
    )

    if missing_stations:
        print(
            "[DB 역 누락] "
            + ", ".join(sorted(missing_stations))
        )

    return station_id_map, station_coordinate_map


def find_nearest_station(
    latitude: float,
    longitude: float,
    station_coordinate_map: dict,
) -> tuple[str | None, float | None]:
    """행사 좌표에서 1km 이내의 가장 가까운 대상 역을 찾는다."""

    nearest_station = None
    nearest_distance = None

    for station_name, (
        station_lat,
        station_lng,
    ) in station_coordinate_map.items():

        distance = haversine_km(
            latitude,
            longitude,
            station_lat,
            station_lng,
        )

        if (
            nearest_distance is None
            or distance < nearest_distance
        ):
            nearest_station = station_name
            nearest_distance = distance

    if (
        nearest_distance is None
        or nearest_distance > MAX_DISTANCE_KM
    ):
        return None, None

    return nearest_station, nearest_distance


def process_culture_events(
    station_coordinate_map: dict,
) -> pd.DataFrame:
    """문화행사 중 대상 역 반경 1km 이내 행사만 반환한다."""

    culture_df = read_csv(CULTURE_PATH)

    if culture_df is None or culture_df.empty:
        return pd.DataFrame()

    culture_df = culture_df.rename(
        columns={
            "공연/행사명": "event_name",
            "자치구": "district",
            "시작일": "start_date",
            "종료일": "end_date",
            "장소": "location",
            "위도(X좌표)": "latitude",
            "경도(Y좌표)": "longitude",
        }
    )

    required_columns = [
        "event_name",
        "district",
        "start_date",
        "end_date",
        "location",
        "latitude",
        "longitude",
    ]

    missing_columns = [
        column for column in required_columns
        if column not in culture_df.columns
    ]

    if missing_columns:
        print(
            f"[문화행사 필수 컬럼 누락] {missing_columns}"
        )
        return pd.DataFrame()

    culture_df["latitude"] = pd.to_numeric(
        culture_df["latitude"],
        errors="coerce",
    )

    culture_df["longitude"] = pd.to_numeric(
        culture_df["longitude"],
        errors="coerce",
    )

    culture_df["start_date"] = pd.to_datetime(
        culture_df["start_date"],
        errors="coerce",
    )

    culture_df["end_date"] = pd.to_datetime(
        culture_df["end_date"],
        errors="coerce",
    )

    culture_df = culture_df.dropna(
        subset=[
            "event_name",
            "start_date",
            "latitude",
            "longitude",
        ]
    ).copy()

    # 종료일이 없으면 시작일과 동일하게 처리
    culture_df["end_date"] = (
        culture_df["end_date"]
        .fillna(culture_df["start_date"])
    )

    mapped_rows = []

    for _, row in culture_df.iterrows():
        station_name, distance_km = find_nearest_station(
            float(row["latitude"]),
            float(row["longitude"]),
            station_coordinate_map,
        )

        if station_name is None:
            continue

        mapped_rows.append({
            "event_name": str(row["event_name"]).strip(),
            "district": (
                None
                if pd.isna(row["district"])
                else str(row["district"]).strip()
            ),
            "location": (
                None
                if pd.isna(row["location"])
                else str(row["location"]).strip()
            ),
            "start_date": row["start_date"],
            "end_date": row["end_date"],
            "station": station_name,
            "distance_km": round(distance_km, 3),
            "source": "문화행사",
        })

    result = pd.DataFrame(mapped_rows)

    print(
        f"문화행사 원본 {len(culture_df):,}건 → "
        f"역 1km 이내 {len(result):,}건"
    )

    return result


def process_sports_events() -> pd.DataFrame:
    """잠실권 체육시설 행사만 시설명 기준으로 잠실역에 연결한다."""

    sports_df = read_csv(SPORTS_PATH)

    if sports_df is None or sports_df.empty:
        return pd.DataFrame()

    sports_df = sports_df.rename(
        columns={
            "제목": "event_name",
            "시작일": "start_date",
            "종료일": "end_date",
            "시설명": "location",
        }
    )

    required_columns = [
        "event_name",
        "start_date",
        "end_date",
        "location",
    ]

    missing_columns = [
        column for column in required_columns
        if column not in sports_df.columns
    ]

    if missing_columns:
        print(
            f"[체육행사 필수 컬럼 누락] {missing_columns}"
        )
        return pd.DataFrame()

    sports_df = sports_df[
        sports_df["location"].isin(
            SPORTS_STATION_MAP.keys()
        )
    ].copy()

    sports_df["station"] = sports_df[
        "location"
    ].map(SPORTS_STATION_MAP)

    sports_df["start_date"] = pd.to_datetime(
        sports_df["start_date"]
        .astype(str)
        .str.replace(r"\.0$", "", regex=True),
        format="%Y%m%d",
        errors="coerce",
    )

    sports_df["end_date"] = pd.to_datetime(
        sports_df["end_date"]
        .astype(str)
        .str.replace(r"\.0$", "", regex=True),
        format="%Y%m%d",
        errors="coerce",
    )

    sports_df = sports_df.dropna(
        subset=[
            "event_name",
            "start_date",
            "station",
        ]
    ).copy()

    sports_df["end_date"] = (
        sports_df["end_date"]
        .fillna(sports_df["start_date"])
    )

    sports_df["district"] = "송파구"
    sports_df["distance_km"] = None
    sports_df["source"] = "체육행사"

    result = sports_df[
        [
            "event_name",
            "district",
            "location",
            "start_date",
            "end_date",
            "station",
            "distance_km",
            "source",
        ]
    ].copy()

    print(
        f"체육행사 잠실권 매핑 완료: "
        f"{len(result):,}건"
    )

    return result


def expand_events_by_date(
    event_df: pd.DataFrame,
) -> pd.DataFrame:
    """행사 기간을 날짜별 한 행으로 펼친다."""

    expanded_rows = []

    for _, row in event_df.iterrows():
        start_date = row["start_date"]
        end_date = row["end_date"]

        if pd.isna(start_date):
            continue

        if pd.isna(end_date):
            end_date = start_date

        # 날짜 오류 방지
        if end_date < start_date:
            end_date = start_date

        for event_date in pd.date_range(
            start=start_date,
            end=end_date,
            freq="D",
        ):
            expanded_rows.append({
                "event_name": row["event_name"],
                "district": row["district"],
                "location": row["location"],
                "date": event_date.date(),
                "station": row["station"],
                "distance_km": row["distance_km"],
                "source": row["source"],
            })

    return pd.DataFrame(expanded_rows)


def build_event_data(
    station_coordinate_map: dict,
) -> pd.DataFrame:
    """문화행사와 체육행사를 합쳐 학습용 행사 데이터를 만든다."""

    culture_df = process_culture_events(
        station_coordinate_map
    )

    sports_df = process_sports_events()

    frames = [
        df for df in [culture_df, sports_df]
        if not df.empty
    ]

    if not frames:
        print("처리할 행사 데이터가 없음")
        return pd.DataFrame()

    event_df = pd.concat(
        frames,
        ignore_index=True,
    )

    # 현재 프로젝트 DB 기간만 사용
    event_df = event_df[
        (event_df["start_date"].dt.year <= 2025)
        & (event_df["end_date"].dt.year >= 2022)
    ].copy()

    event_df = expand_events_by_date(event_df)

    if event_df.empty:
        print("날짜별로 펼칠 행사 데이터가 없음")
        return pd.DataFrame()

    event_df["date"] = pd.to_datetime(
        event_df["date"]
    )

    event_df = event_df[
        (event_df["date"].dt.year >= 2022)
        & (event_df["date"].dt.year <= 2025)
    ].copy()

    # 동일한 행사 중복 제거
    event_df["event_name"] = (
        event_df["event_name"]
        .astype(str)
        .str.strip()
    )

    event_df = event_df.drop_duplicates(
        subset=[
            "date",
            "station",
            "event_name",
        ],
        keep="first",
    )

    # 역·날짜별 행사 개수
    event_df["event_count"] = (
        event_df
        .groupby(
            ["date", "station"]
        )["event_name"]
        .transform("count")
    )

    event_df["is_event_day"] = 1

    event_df["year"] = event_df["date"].dt.year
    event_df["month"] = event_df["date"].dt.month
    event_df["day"] = event_df["date"].dt.day
    event_df["weekday"] = event_df[
        "date"
    ].dt.dayofweek

    event_df = event_df.sort_values(
        by=[
            "date",
            "station",
            "event_name",
        ]
    ).reset_index(drop=True)

    return event_df


def insert_event_data(
    event_df: pd.DataFrame,
    station_id_map: dict,
) -> None:

    if event_df.empty:
        print("DB에 적재할 행사 데이터가 없음")
        return

    db_rows = []

    for _, row in event_df.iterrows():
        station_id = station_id_map.get(
            row["station"]
        )

        if station_id is None:
            continue

        event_date = row["date"].date()

        db_rows.append({
            "station_id": int(station_id),
            "event_name": str(
                row["event_name"]
            ).strip(),
            "district": (
                None
                if pd.isna(row["district"])
                else str(row["district"])
            ),
            "start_date": event_date,
            "end_date": event_date,
            "event_count": int(
                row["event_count"]
            ),
        })

    if not db_rows:
        print("DB에 적재할 행사 데이터가 없음")
        return

    with SessionFactory() as session:
        stmt = insert(Event).values(db_rows)

        # 기존 DB 데이터 또는 같은 배치 내 중복 무시
        stmt = stmt.prefix_with("IGNORE")

        result = session.execute(stmt)
        session.commit()

        inserted = result.rowcount
        skipped = len(db_rows) - inserted

    print(
        f"DB INSERT 완료: {inserted:,}개 삽입 / "
        f"{skipped:,}개 중복 스킵"
    )


def main():
    print("행사 데이터 전처리 및 DB 적재 시작")

    with SessionFactory() as session:
        station_id_map, station_coordinate_map = (
            load_target_stations(session)
        )

    if not station_coordinate_map:
        print("대상 역 좌표가 DB에 없어 종료")
        return

    event_df = build_event_data(
        station_coordinate_map
    )

    if event_df.empty:
        return

    insert_event_data(
        event_df,
        station_id_map,
    )


if __name__ == "__main__":
    main()