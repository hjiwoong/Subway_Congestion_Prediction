import sys
from pathlib import Path

import pandas as pd
from sqlalchemy import select
from sqlalchemy.dialects.mysql import insert

# 프로젝트 루트를 Python 경로에 추가
BASE_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE_DIR))

from database.db_connection import SessionFactory
from models.models import SubwaySchoolProcessed, SubwayStation


# =====================
# 1. 프로젝트 경로
# =====================

RAW_DIR = BASE_DIR / "data" / "raw" / "subway_schools"

# 대학 CSV 행정구 -> 역 매핑
DISTRICT_STATION_MAP = {
    "강남구": "강남역",
    "서초구": "강남역",
    "마포구": "홍대입구역",
    "성동구": "성수역",
    "송파구": "잠실역",
    "중구": "동역사역",
}


# 초·중·고 CSV 파일명 -> 역 매핑
FILE_STATION_MAP = {
    "subway_gangnam_school.csv": "강남역",
    "subway_seocho_school.csv": "강남역",
    "subway_mapo_school.csv": "홍대입구역",
    "subway_seongdong_school.csv": "성수역",
    "subway_songpa_school.csv": "잠실역",
    "subway_junggu_school.csv": "동역사역",
}

SCHOOL_PATHS = [
    RAW_DIR / "subway_gangnam_school.csv",
    RAW_DIR / "subway_seocho_school.csv",
    RAW_DIR / "subway_mapo_school.csv",
    RAW_DIR / "subway_seongdong_school.csv",
    RAW_DIR / "subway_songpa_school.csv",
    RAW_DIR / "subway_junggu_school.csv",
]

UNIVERSITY_PATH = RAW_DIR / "subway_university.csv"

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


def read_csv(file_path: Path) -> pd.DataFrame | None:
    """CSV 인코딩 차이를 고려해 파일을 읽는다."""

    if not file_path.exists():
        print(f"[파일 없음] {file_path.name}")
        return None

    for encoding in ["cp949", "utf-8-sig", "utf-8"]:
        try:
            return pd.read_csv(
                file_path,
                encoding=encoding,
            )
        except UnicodeDecodeError:
            continue
        except Exception as e:
            print(f"[로드 실패] {file_path.name}: {e}")
            return None

    print(f"[인코딩 실패] {file_path.name}")
    return None


def normalize_school_type(value: str) -> str | None:
    """학교종류명을 초등학교·중학교·고등학교로 통일한다."""

    value = str(value).strip()

    if "초등학교" in value:
        return "elementary"

    if "중학교" in value:
        return "middle"

    if "고등학교" in value:
        return "high"

    return None


def load_school_data() -> pd.DataFrame:
    """6개 자치구 학교 CSV를 읽고 역별 초·중·고 개수를 집계한다."""

    frames = []

    for file_path in SCHOOL_PATHS:
        df = read_csv(file_path)

        if df is None or df.empty:
            continue

        required_columns = [
            "학교종류명",
            "표준학교코드",
            "학교명",
            "도로명주소",
            "소재지명",
        ]

        missing_columns = [
            column
            for column in required_columns
            if column not in df.columns
        ]

        if missing_columns:
            print(
                f"[학교 컬럼 누락] {file_path.name}: "
                f"{missing_columns}"
            )
            continue

        df = df[required_columns].copy()

        df = df.rename(
            columns={
                "학교종류명": "school_type",
                "표준학교코드": "school_code",
                "학교명": "school_name",
                "도로명주소": "road_address",
                "소재지명": "district",
            }
        )
        # CSV 파일명 기준으로 역 매핑
        df["station"] = FILE_STATION_MAP[file_path.name]

        frames.append(df)

    if not frames:
        return pd.DataFrame()

    school_df = pd.concat(
        frames,
        ignore_index=True,
    )

    school_df["school_type"] = school_df[
        "school_type"
    ].apply(normalize_school_type)

    school_df = school_df.dropna(
        subset=[
            "school_type",
            "school_code",
            "school_name",
            "station",
        ]
    ).copy()

    # 동일 학교 중복 제거
    school_df = school_df.drop_duplicates(
        subset=["school_code"]
    )

    school_count_df = (
        school_df
        .groupby(
            ["station", "school_type"]
        )
        .size()
        .unstack(fill_value=0)
        .reset_index()
    )

    for column in [
        "elementary",
        "middle",
        "high",
    ]:
        if column not in school_count_df.columns:
            school_count_df[column] = 0

    school_count_df = school_count_df.rename(
        columns={
            "elementary": "elementary_count",
            "middle": "middle_count",
            "high": "high_count",
        }
    )

    return school_count_df[
        [
            "station",
            "elementary_count",
            "middle_count",
            "high_count",
        ]
    ]


def load_university_data() -> pd.DataFrame:
    """대학 CSV를 읽고 역별 대학·전문대학 개수를 집계한다."""

    university_df = read_csv(UNIVERSITY_PATH)

    if university_df is None or university_df.empty:
        return pd.DataFrame(
            columns=[
                "station",
                "university_count",
            ]
        )

    required_columns = [
        "학교명",
        "주소",
        "행정구",
    ]

    missing_columns = [
        column
        for column in required_columns
        if column not in university_df.columns
    ]

    if missing_columns:
        print(
            f"[대학 컬럼 누락] {missing_columns}"
        )
        return pd.DataFrame(
            columns=[
                "station",
                "university_count",
            ]
        )

    university_df = university_df[
        required_columns
    ].copy()

    university_df = university_df.rename(
        columns={
            "학교명": "school_name",
            "주소": "road_address",
            "행정구": "district",
        }
    )

    university_df["station"] = university_df[
        "district"
    ].map(DISTRICT_STATION_MAP)

    university_df = university_df.dropna(
        subset=[
            "school_name",
            "station",
        ]
    ).copy()

    university_df = university_df.drop_duplicates(
        subset=["school_name"]
    )

    return (
        university_df
        .groupby(
            "station",
            as_index=False,
        )
        .agg(
            university_count=(
                "school_name",
                "count",
            )
        )
    )


def build_school_data() -> pd.DataFrame:
    """일반 학교와 대학 데이터를 합쳐 역별 학교 특성 데이터를 만든다."""

    school_df = load_school_data()
    university_df = load_university_data()

    if school_df.empty:
        print("처리할 학교 데이터가 없음")
        return pd.DataFrame()

    result_df = school_df.merge(
        university_df,
        on="station",
        how="left",
    )

    result_df["university_count"] = (
        result_df["university_count"]
        .fillna(0)
        .astype(int)
    )

    count_columns = [
        "elementary_count",
        "middle_count",
        "high_count",
        "university_count",
    ]

    for column in count_columns:
        result_df[column] = (
            result_df[column]
            .fillna(0)
            .astype(int)
        )

    result_df["total_school_count"] = (
        result_df[count_columns].sum(axis=1)
    )

    result_df = result_df.sort_values(
        by="station"
    ).reset_index(drop=True)

    print(
        f"학교 데이터 정제 완료: "
        f"{len(result_df):,}개 역"
    )

    return result_df


def insert_school():
    """역별 학교 특성 데이터를 DB에 저장한다."""

    school_df = build_school_data()

    if school_df.empty:
        print("DB에 적재할 학교 데이터가 없음")
        return

    with SessionFactory() as session:
        stations = session.execute(
            select(SubwayStation)
        ).scalars().all()

        station_map = {
            normalize_station_name(
                station.station_name
            ): station.id
            for station in stations
        }

        db_rows = []

        for _, row in school_df.iterrows():
            station_id = station_map.get(
                row["station"]
            )

            if station_id is None:
                print(
                    f"[역 매칭 실패] "
                    f"{row['station']}"
                )
                continue

            db_rows.append({
                "station_id": int(station_id),
                "elementary_count": int(
                    row["elementary_count"]
                ),
                "middle_count": int(
                    row["middle_count"]
                ),
                "high_count": int(
                    row["high_count"]
                ),
                "university_count": int(
                    row["university_count"]
                ),
                "total_school_count": int(
                    row["total_school_count"]
                ),
            })

        if not db_rows:
            print("DB에 적재할 데이터가 없음")
            return

        stmt = insert(
            SubwaySchoolProcessed
        ).values(db_rows)

        stmt = stmt.prefix_with("IGNORE")

        result = session.execute(stmt)
        session.commit()

        inserted = result.rowcount
        skipped = len(db_rows) - inserted

        print(
            f"완료: {inserted:,}개 삽입 / "
            f"{skipped:,}개 중복 스킵"
        )


if __name__ == "__main__":
    print("역별 학교 데이터 DB 적재")
    insert_school()