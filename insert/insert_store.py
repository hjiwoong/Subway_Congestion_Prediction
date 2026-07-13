import sys
import os
from pathlib import Path
import pandas as pd
from sqlalchemy import select

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db_connection import SessionFactory
from models.models import SubwayStoreProcessed, SubwayStation
from sqlalchemy.dialects.mysql import insert

# =====================
# 1. 프로젝트 경로 확인
# =====================
CURRENT_DIR = Path(__file__).resolve().parent
BASE_DIR = CURRENT_DIR.parents[1]

# =====================
# 2. 필터링 조건 설정
# =====================
STATION_AREA_MAP = {
    # 홍대입구역
    "홍대입구역 3번": "홍대입구역",
    "홍대입구역(홍대)": "홍대입구역",
    "홍대 걷고싶은거리": "홍대입구역",
    "연남동": "홍대입구역",
    "서교동": "홍대입구역",

    # 잠실역
    "잠실역": "잠실역",

    # 성수역
    "성수역": "성수역",
    "성수역 골목형상점가": "성수역",
    "성수동카페거리": "성수역",

    # 동대문역사문화공원역
    "동대문역사문화공원역": "동역사역",
    "동대문패션타운 관광특구": "동역사역",

    # 강남역
    "강남역": "강남역",
}
CATEGORY_FILTER = ['양식음식점', '일식음식점', '중식음식점', '한식음식점', '호프-간이주점']


def normalize_station_name(name: str) -> str:
    name = str(name).strip()

    if '홍대' in name:
        return "홍대입구역"
    elif '잠실역' in name:
        return "잠실역"
    elif '성수' in name:
        return "성수역"
    elif '동대문' in name:
        return "동역사역"
    elif '강남역' in name:
        return "강남역"

    name = name.split("(")[0].strip()
    if not name.endswith("역"):
        name += "역"
    return name


def insert_subway_store():
    df_list = []

    for i in range(22, 26):
        csv_path = BASE_DIR / 'data' / 'raw' / 'subway_store' / f'subWay_Store_{i}_raw.csv'

        if not csv_path.exists():
            print(f"{csv_path.name} 파일이 존재하지 않음")
            continue

        raw_df = pd.read_csv(csv_path, encoding='cp949')

        columns_to_keep = [
            '기준_년분기_코드', '상권_코드_명', '서비스_업종_코드_명',
            '월요일_매출_건수', '화요일_매출_건수', '수요일_매출_건수', '목요일_매출_건수',
            '금요일_매출_건수', '토요일_매출_건수', '일요일_매출_건수',
            '시간대_건수~06_매출_건수', '시간대_건수~11_매출_건수', '시간대_건수~14_매출_건수',
            '시간대_건수~17_매출_건수', '시간대_건수~21_매출_건수', '시간대_건수~24_매출_건수'
        ]
        filtered_cols_df = raw_df[columns_to_keep].copy()

        condition = filtered_cols_df["상권_코드_명"].isin(
            STATION_AREA_MAP.keys()
        )

        final_df = filtered_cols_df[
            condition
            & filtered_cols_df["서비스_업종_코드_명"].isin(CATEGORY_FILTER)
            ].copy()

        final_df["상권_코드_명"] = final_df["상권_코드_명"].map(
            STATION_AREA_MAP
        )

        if final_df.empty:
            continue

        df_list.append(final_df)

    if not df_list:
        print("처리할 데이터 파일이 없습니다.")
        return

    combined_df = pd.concat(df_list, axis=0, ignore_index=True)

    combined_df['서비스_업종_코드_명'] = 'food_store'
    combined_df['year'] = combined_df['기준_년분기_코드'].astype(str).str[:4].astype(int)
    combined_df['quarter'] = combined_df['기준_년분기_코드'].astype(str).str[-1].astype(int)

    numeric_cols = [c for c in combined_df.columns if '건수' in c]
    combined_df = combined_df.groupby(
        ['year', 'quarter', '상권_코드_명', '서비스_업종_코드_명'],
        as_index=False
    )[numeric_cols].sum()

    combined_df = combined_df.sort_values(by=['year', 'quarter', '상권_코드_명']).reset_index(drop=True)

    combined_df['평일_매출_건수'] = (
            combined_df['월요일_매출_건수'] + combined_df['화요일_매출_건수'] +
            combined_df['수요일_매출_건수'] + combined_df['목요일_매출_건수'] + combined_df['금요일_매출_건수']
    )
    combined_df['주말_매출_건수'] = combined_df['토요일_매출_건수'] + combined_df['일요일_매출_건수']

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
        for _, row in combined_df.iterrows():
            station_name = row['상권_코드_명']
            station_id = station_map.get(station_name)

            if not station_id:
                print(f"[역 매칭 실패] 변환후 역명={station_name}")
                continue

            db_rows.append({
                "year": int(row['year']),
                "quarter": int(row['quarter']),
                "station_id": int(station_id),
                "service_name": row['서비스_업종_코드_명'],
                "mon_sales": int(row['월요일_매출_건수']),
                "tue_sales": int(row['화요일_매출_건수']),
                "wed_sales": int(row['수요일_매출_건수']),
                "thu_sales": int(row['목요일_매출_건수']),
                "fri_sales": int(row['금요일_매출_건수']),
                "sat_sales": int(row['토요일_매출_건수']),
                "sun_sales": int(row['일요일_매출_건수']),
                "sales_00_06": int(row['시간대_건수~06_매출_건수']),
                "sales_06_11": int(row['시간대_건수~11_매출_건수']),
                "sales_11_14": int(row['시간대_건수~14_매출_건수']),
                "sales_14_17": int(row['시간대_건수~17_매출_건수']),
                "sales_17_21": int(row['시간대_건수~21_매출_건수']),
                "sales_21_24": int(row['시간대_건수~24_매출_건수']),
                "weekday_sales": int(row['평일_매출_건수']),
                "weekend_sales": int(row['주말_매출_건수']),
            })

        if not db_rows:
            print("적재할 데이터 리스트가 없음")
            return

        stmt = insert(SubwayStoreProcessed).values(db_rows)
        stmt = stmt.prefix_with("IGNORE")

        result = session.execute(stmt)
        session.commit()

        total_inserted = result.rowcount
        total_skipped = len(db_rows) - total_inserted

        print(f"\n삽입 {total_inserted:,}건 / 중복 스킵 {total_skipped:,}건")


if __name__ == '__main__':
    insert_subway_store()