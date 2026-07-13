import sys
import os
from pathlib import Path
import pandas as pd
from sqlalchemy import select

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db_connection import SessionFactory
from models.models import WeatherProcessed

# =====================
# 파일 경로 설정
# =====================
CURRENT_DIR = Path(__file__).resolve().parent
BASE_DIR = CURRENT_DIR.parents[1]

CSV_PATH = BASE_DIR / 'data' / 'raw' / 'weather.csv'


def load_weather_data(file_path):
    if not file_path.exists():
        print(f"{file_path.name} 파일이 존재하지 않음")
        return None
    try:
        df = pd.read_csv(file_path, encoding='cp949')
    except Exception as e:
        print(f"{file_path.name} 로드 실패: {e}")
        return None

    df.columns = df.columns.str.strip()

    if '일시' not in df.columns:
        print("CSV 파일에 '일시' 컬럼이 존재하지 않습니다.")
        return None

    df['일시'] = pd.to_datetime(df['일시'].astype(str).str.strip(), errors='coerce')
    df = df.dropna(subset=['일시'])

    target_mapping = {
        '일시': 'date',
        '평균기온(°C)': 'temp',
        '일강수량(mm)': 'rainfall',
        '평균 풍속(m/s)': 'wind_speed',
        '평균 상대습도(%)': 'humid',
        '일 최심신적설(cm)': 'snowfall'
    }

    available_cols = [c for c in target_mapping.keys() if c in df.columns]
    df = df[available_cols].copy()
    df = df.rename(columns=target_mapping)

    for eng_col in ['temp', 'rainfall', 'wind_speed', 'humid', 'snowfall']:
        if eng_col not in df.columns:
            df[eng_col] = None

    numeric_cols = ['temp', 'rainfall', 'wind_speed', 'humid', 'snowfall']

    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors='coerce')

    # 강수량 결측치는 비가 오지 않은 것으로 판단하여 0으로 처리
    df['rainfall'] = df['rainfall'].fillna(0)

    # 적설량 결측치는 눈이 오지 않은 것으로 판단하여 0으로 처리
    df['snowfall'] = df['snowfall'].fillna(0)

    # 평균 풍속 결측치는 전체 풍속 중앙값으로 처리
    df['wind_speed'] = df['wind_speed'].fillna(
        df['wind_speed'].median()
    )
    df['year'] = df['date'].dt.year
    df['month'] = df['date'].dt.month
    df['day'] = df['date'].dt.day
    df['quarter'] = df['date'].dt.quarter

    print(f"{file_path.name} 정제 완료, 대상 행수: {len(df)}개)")
    return df


def insert_weather():
    combined_weather = load_weather_data(CSV_PATH)

    if combined_weather is None or combined_weather.empty:
        print("적재할 데이터가 없음")
        return

    combined_weather = combined_weather.sort_values('date').reset_index(drop=True)


    with SessionFactory() as session:
        inserted = 0
        skipped = 0

        for _, row in combined_weather.iterrows():
            target_date = row["date"].date()

            # 중복 체크
            stmt = select(WeatherProcessed).where(WeatherProcessed.date == target_date)
            exists = session.scalar(stmt)

            if exists:
                skipped += 1
                continue

            weather_record = WeatherProcessed(
                date=target_date,
                temp=row['temp'] if pd.notna(row['temp']) else None,
                rainfall=row['rainfall'] if pd.notna(row['rainfall']) else None,
                wind_speed=row['wind_speed'] if pd.notna(row['wind_speed']) else None,
                humid=row['humid'] if pd.notna(row['humid']) else None,
                snowfall=row['snowfall'] if pd.notna(row['snowfall']) else None,
                year=int(row['year']),
                month=int(row['month']),
                day=int(row['day']),
                quarter=int(row['quarter'])
            )
            session.add(weather_record)
            inserted += 1

        session.commit()
        print(
            f"\n 완료: {inserted}개 날씨 데이터 삽입 / "
            f"{skipped}개 날씨 데이터 스킵"
        )


if __name__ == '__main__':
    print("기상청 날씨 통합 데이터 DB 적재(2022~2025년)")
    insert_weather()