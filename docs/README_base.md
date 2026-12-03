# 🚇 서울 지하철 시간대별 승객 수 예측 시스템

> 공공데이터와 머신러닝을 활용한 서울 지하철 시간대별 승객 수 예측 웹 서비스

- **서비스**: https://subproject-production.up.railway.app
- **Swagger**: https://subproject-production.up.railway.app/docs

---
# 프로젝트 시작하게 된 이유

출퇴근 시간이나 행사 기간에는 특정 지하철역의 승객 수가 급격하게 증가합니다.

하지만 이용자는 해당 시간대의 혼잡도를 미리 확인하기 어렵고,
운영기관 또한 수요 변화를 예측하기 쉽지 않습니다.

이를 해결하기 위해
서울 열린데이터와 다양한 외부 데이터를 활용하여
시간대별 승객 수를 예측하는 AI 서비스를 개발하였습니다.

### 한 줄 서비스

사용자

↓

날짜·시간 선택

↓

FastAPI

↓

LightGBM

↓

혼잡도 계산

↓

예측 결과

↓

Prediction History 저장


# 프로젝트 소개

서울 열린데이터광장의 **지하철 승하차 데이터**를 기반으로
역별·시간대별 승객 수를 예측하는 머신러닝 프로젝트입니다.

단순히 지하철 데이터만 사용하는 것이 아니라

- 공휴일
- 행사 정보
- 유동인구
- 상권 데이터
- 학교 데이터

등 다양한 외부 데이터를 함께 활용하여 예측 정확도를 향상시켰습니다.

학습된 모델은 FastAPI와 연동하여
사용자가 날짜와 시간을 선택하면
예측 결과를 실시간으로 확인할 수 있도록 구현했습니다.

---

# 프로젝트 목표

- 서울 지하철 시간대별 승객 수 예측
- 다양한 외부 데이터 활용
- FastAPI 기반 AI 예측 서비스
- LightGBM 기반 회귀 모델 구축
- Optuna 하이퍼파라미터 최적화
- MLflow 실험 관리

---

## 🔄 서비스 흐름도
<img src="../img/Seee.png" width="850">

---

## 🏗️ 시스템 아키텍처

```text
                   서울 열린데이터

        ┌──────────────┼──────────────┐
        │              │              │
     지하철        공휴일/행사      상권/유동인구
        │              │              │
        └──────────────┼──────────────┘
                       │
                 데이터 수집
                       │
                       ▼
                    MySQL
                       │
                       ▼
              Feature Engineering
                       │
                       ▼
             Machine Learning Model
        │
              (LightGBM + Optuna)
                       │
                       ▼
             subway_final_model_v10.pkl
                       │
                       ▼
                  FastAPI API
                       │
                       ▼
               HTML / CSS / JS
                       │
                       ▼
                    사용자
```

---

## 📂 프로젝트 구조

```text
subway_project/
│
├── auth/                    # JWT 인증 및 로그인
│
├── data/
│   ├── collect/             # 공공데이터 수집
│   ├── config/              # 데이터 설정
│   ├── insert/              # DB 적재
│   ├── processed/           # 학습 데이터 생성
│   └── raw/                 # 원본 데이터
│
├── database/
│   ├── db_connection.py
│   └── orm.py
│
├── experiment_results/      # 모델 평가 결과
├── img/                     # Readme.md 이미지
│
├── ml/
│   ├── baseline/            # 베이스라인 모델
│   ├── prediction_data.py
│   ├── preprocess.py
│   ├── predictor.py
│   └── subway_ml.ipynb
│
├── models/
│
├── models_pkl/
│   ├── subway_final_model_v10.pkl
│   └── subway_2025_holdout_predictions.csv
├── routers/
│
├── schemas/
│
├── static/
│
├── templates/
│
├── main.py
├── requirements.txt
└── README.md
```

---

## 📊 데이터 구성

| 데이터 | 내용 |
|---------|------|
| 지하철 승하차 | 서울 열린데이터광장 |
| 공휴일 | 공공데이터포털 |
| 행사 | 서울시 행사 데이터 |
| 유동인구 | 서울 생활인구 |
| 상권 | 서울시 상권 데이터 |
| 학교 | 서울 열린데이터 |

---

## 🔗 데이터 파이프라인

```text
공공데이터 수집

↓

MySQL 저장

↓

데이터 정제

↓

외부 데이터 Join

↓

Feature Engineering

↓

학습 데이터 생성

↓

모델 학습

↓

최종 모델 저장

↓

FastAPI 서비스
```

---

# 🔧 Feature Engineering

모델이 시간대별 승객 수의 패턴을 효과적으로 학습할 수 있도록
원본 데이터와 외부 데이터를 결합하고, 시간적 특성과 지역 특성을 반영한
피처를 생성하였다.

---

## 전체 Feature 생성 과정

```text
지하철 승하차 데이터
        │
        ├── 날짜 정보 생성
        ├── 공휴일 데이터 병합
        ├── 기상 데이터 병합
        ├── 상권 데이터 병합
        ├── 생활인구 데이터 병합
        ├── 행사 데이터 병합
        ├── 학교 데이터 병합
        └── 역명 정규화
                │
                ▼
      Feature Engineering
                │
                ▼
       머신러닝 학습 데이터 생성
```

---

## 생성한 Feature

### 1. 기본 정보

| Feature | 설명 |
|----------|------|
| station_id | 역 ID |
| station_name | 역명 |
| use_date | 이용 날짜 |
| hour | 시간(06~23시) |
| passenger_count | 예측 대상(Target) |

---

### 2. 날짜 Feature

시간적인 패턴을 학습하기 위해 날짜 정보를 생성하였다.

| Feature | 설명 |
|----------|------|
| year | 연도 |
| quarter | 분기 |
| month | 월 |
| day | 일 |
| day_of_week | 요일 |
| week_of_year | 연중 주차 |
| is_weekend | 주말 여부 |
| is_holiday | 공휴일 여부 |

---

### 3. 기상 Feature

날씨 변화가 지하철 이용객 수에 영향을 줄 것으로 가정하여 추가하였다.

| Feature | 설명 |
|----------|------|
| temp | 평균 기온 |
| rainfall | 강수량 |
| humid | 습도 |
| wind_speed | 풍속 |
| snowfall | 적설량 |

---

### 4. 상권(매출) Feature

역 주변 상권 규모와 시간대별 소비 패턴을 반영하였다.

#### 요일별 매출

- mon_sales
- tue_sales
- wed_sales
- thu_sales
- fri_sales
- sat_sales
- sun_sales

#### 시간대별 매출

- sales_00_06
- sales_06_11
- sales_11_14
- sales_14_17
- sales_17_21
- sales_21_24

#### 기타

- weekday_sales
- weekend_sales

---

### 5. 생활인구 Feature

생활인구 규모와 연령 분포가 지하철 이용량에 영향을 줄 것으로 가정하였다.

#### 전체 인구

- total_population

#### 성별

- male_population
- female_population

#### 연령별

- age_10
- age_20
- age_30
- age_40
- age_50
- age_60_above

#### 시간대별 생활인구

- population_00_06
- population_06_11
- population_11_14
- population_14_17
- population_17_21
- population_21_24

#### 요일별 생활인구

- mon_population
- tue_population
- wed_population
- thu_population
- fri_population
- sat_population
- sun_population

---

### 6. 행사 Feature

행사 개최 시 특정 역의 승객 수 증가를 반영하기 위해 생성하였다.

| Feature | 설명 |
|----------|------|
| event_count | 행사 개수 |
| is_event_day | 행사 여부(0/1) |

---

### 7. 학교 Feature

등·하교 시간대 이용객 증가를 반영하기 위해 학교 데이터를 활용하였다.

| Feature | 설명 |
|----------|------|
| elementary_count | 초등학교 수 |
| middle_count | 중학교 수 |
| high_count | 고등학교 수 |
| university_count | 대학교 수 |
| total_school_count | 전체 학교 수 |

---

### 8. 역명 정규화

데이터셋마다 역명이 서로 다르게 표기되는 문제를 해결하기 위해
모든 역명을 프로젝트 표준 형식으로 통일하였다.

예시

- 잠실(송파구청) → 잠실역
- 구로디지털단지 → 구로디지털단지역
- 홍대입구 → 홍대입구역

또한 프로젝트에서는 **2호선 주요 10개 역**만을 대상으로 학습 데이터를 구축하였다.

---

## Feature Engineering 요약

| Feature Group | Feature 수 |
|---------------|-----------:|
| 기본 정보 | 5 |
| 날짜 정보 | 8 |
| 기상 | 5 |
| 상권 | 15 |
| 생활인구 | 16 |
| 행사 | 2 |
| 학교 | 5 |
| **Total** | **56개 Feature + Target** |

---

## Feature Engineering 효과

- 다양한 공공데이터와 외부 데이터를 통합하여 모델 입력 정보를 확장
- 시간적 특성과 지역적 특성을 함께 반영
- 공휴일·행사·기상 등 외부 환경 요인을 고려한 예측 가능
- 역별 특성과 주변 환경을 함께 학습하여 일반화 성능 향상

---
# 🤖 머신러닝 파이프라인

## 데이터 분할 전략

지하철 승객 수 데이터는 시간의 흐름에 따라 패턴이 달라지는 시계열 성격을 가지므로,
데이터를 무작위로 섞지 않고 날짜순으로 분할했습니다.

```text
과거 ───────────────────────────────▶ 미래

Train              Validation              2025 Hold-out
모델 학습           모델 비교·튜닝           최종 일반화 성능 검증
```

과거 통계 피처는 각 시점 이전의 데이터만 사용하여 미래 정보가 학습에 포함되지 않도록 구성했습니다.

---

## 가설 수립 및 검증

모델 학습 전 승객 수에 영향을 줄 것으로 예상되는 요인을 가설로 설정하고,
EDA와 피처 추가 실험을 통해 모델 반영 여부를 검토했습니다.

| 번호   | 가설 | 검증 데이터·피처 | 반영 방향 |
|:----:|:---|:---|:---|
|  H1  | 출퇴근 시간대에는 승객 수가 증가할 것이다. | 시간, 시간대 평균, 출퇴근 구간 | 시간·피크 시간 피처 |
|  H2  | 평일과 주말의 이용 패턴은 다를 것이다. | 요일, 주말 여부, 요일별 통계 | 요일·주말 피처 |
|  H3  | 역마다 기본 이용량과 시간대 패턴이 다를 것이다. | 역별 평균, 역×시간 평균 | 역 기반 과거 통계 |
|  H4  | 공휴일에는 일반 평일과 다른 이용 패턴이 나타날 것이다. | 공휴일 여부 | 공휴일 피처 |
|  H5  | 행사 개최 시 인근 역 이용객이 증가할 것이다. | 행사 기간, 행사 수, 역 매핑 | 행사 피처 |
|  H6  | 생활인구가 많은 지역은 지하철 이용량도 높을 것이다. | 총인구, 성별·연령·시간대별 인구 | 생활인구 피처 |
|  H7  | 상권 규모와 매출 패턴은 지하철 수요와 관련될 것이다. | 업종, 요일별·시간대별 매출 | 상권 피처 |
|  H8  | 학교 밀집 지역은 등·하교 시간대 이용량에 영향을 줄 것이다. | 학교 유형별 개수 | 학교 피처 |
|  H9  | 시간과 요일은 반복되는 순환 패턴을 가질 것이다. | 시간·요일 Sin/Cos 변환 | 순환형 피처 |
| H10  | 기상 조건은 지하철 이용 패턴에 영향을 줄 것이다. | 기온, 강수량, 습도, 풍속, 적설량 | 기상 피처 비교 |

> 위 가설은 인과관계를 확정하기 위한 것이 아니라, 피처 설계와 모델 실험 방향을 정하기 위한 분석 가설입니다.

---

# 🧩 트러블슈팅

프로젝트를 진행하면서 발생했던 주요 문제와 해결 과정을 정리했습니다.

| 문제 | 원인 | 해결 | 결과 |
|:---|:---|:---|:---|
| 시계열 데이터 누수 가능성 | 무작위 데이터 분할 시 미래 정보가 학습 데이터에 포함될 가능성 | Train → Validation → 2025 Hold-out 순으로 시간 기준 분할하고 과거 데이터만 사용하여 통계 Feature 생성 | 데이터 누수를 방지하고 실제 서비스 환경과 유사한 평가 수행 |
| Optuna 학습 시간이 과도하게 증가 | 탐색 범위와 Trial 수가 커서 일부 모델의 학습 시간이 매우 길어짐 | 탐색 범위를 조정하고 성능이 우수한 모델 위주로 튜닝 수행 | 학습 시간을 단축하면서도 최적의 하이퍼파라미터 확보 |
| MLflow 실행 오류 | MLflow 및 관련 라이브러리 버전 충돌 | requirements 버전을 통일하고 가상환경을 재설치 | 모든 실험 결과와 파라미터를 정상적으로 기록 |
| API, CSV, DB 간 역명 불일치 | 데이터셋마다 역명이 서로 다른 형식으로 저장 | 역명 정규화 함수(`normalize_station_name`)를 적용 | 모든 데이터셋을 동일한 역명 기준으로 안정적으로 병합 |
| JWT 인증 오류(401 Unauthorized) | 만료된 Access Token 사용 | 로그인 후 JWT를 재발급하고 Authorization 헤더 적용 | 관심 역 및 사용자 기능 정상 동작 |
| 예측 기록이 다른 사용자에게도 표시됨 | localStorage 기반으로 예측 기록을 저장 | Prediction History를 MySQL DB에 사용자별 저장 | 사용자별 예측 기록이 완전히 분리됨 |
| 관심 역과 건의사항이 브라우저에 저장됨 | 일부 기능이 localStorage 기반으로 구현되어 있었음 | Favorite, Suggestion 기능을 모두 MySQL DB 기반으로 변경 | 로그인한 사용자 기준으로 데이터 관리 가능 |
| suggestion_time 컬럼 오류 | ORM 모델은 수정했지만 기존 MySQL 테이블 구조는 변경되지 않음 | 기존 suggestion 테이블 삭제 후 ORM(create_all)으로 재생성 | 시간 컬럼이 정상 생성되고 관리자 페이지에서 조회 가능 |
| 건의사항 처리 상태가 사용자 화면에 반영되지 않음 | 관리자 변경 후 DB를 다시 조회하지 않음 | 사용자 화면에서 DB를 재조회하도록 수정 | 처리전 / 처리중 / 처리완료 상태를 실시간 확인 가능 |
| last_login_at 값이 저장되지 않음 | 로그인 성공 시 최근 로그인 시간을 저장하지 않음 | 로그인 성공 후 현재 시간을 DB에 저장 | 관리자 페이지에서 최근 로그인 시간 확인 가능 |
| Railway 배포 시 MySQL 연결 실패 | Railway 환경변수(DB_HOST 등)가 설정되지 않음 | 환경변수 및 DB 연결 문자열 수정 | 배포 환경에서도 정상적으로 DB 연결 |

---

## 개선 결과

- LocalStorage 기반 기능을 **MySQL DB 기반**으로 통일
- 예측 기록, 관심 역, 건의사항을 **사용자별 데이터**로 관리
- 관리자와 사용자 간 건의사항 상태를 실시간으로 동기화
- 데이터 누수를 방지하는 시계열 학습 구조 적용
- Optuna를 이용한 하이퍼파라미터 자동 최적화
- MLflow 기반 실험 관리 및 성능 비교 환경 구축
- Railway 배포 환경에서 FastAPI와 MySQL 연동 완료

---

---

## 사용 모델

### 단일 모델
- Linear Regression
- Ridge
- Random Forest
- Gradient Boosting
- XGBoost
- LightGBM

### 비교 실험
- Voting Regressor
- OOF Stacking

> Voting과 OOF Stacking은 성능 비교 실험으로 수행했으며, 실제 FastAPI 서비스에는 최종 선정된 **LightGBM 단일 모델**을 적용했습니다.

---

## 하이퍼파라미터 튜닝

RandomForest, XGBoost, LightGBM 모델을 대상으로 Optuna 기반 자동 최적화를 수행했습니다.

```text
Optuna Trial
    ↓
후보 파라미터 조합 생성
    ↓
모델 학습
    ↓
Validation 예측
    ↓
RMSLE 계산
    ↓
RMSLE가 최소인 조합 선택
```

### LightGBM 주요 튜닝 항목

| 파라미터 | 역할 |
|:---|:---|
| `n_estimators` | 생성할 부스팅 트리 수 |
| `learning_rate` | 각 트리의 학습률 |
| `num_leaves` | 최대 리프 노드 수 |
| `max_depth` | 트리 최대 깊이 |
| `min_child_samples` | 리프 노드의 최소 데이터 수 |
| `subsample` | 학습에 사용할 데이터 비율 |
| `colsample_bytree` | 학습에 사용할 피처 비율 |
| `reg_alpha` | L1 규제 강도 |
| `reg_lambda` | L2 규제 강도 |

모든 실험의 파라미터와 성능 지표는 MLflow에 기록해 모델별 결과를 비교했습니다.

---

## 평가 지표

- RMSLE
- RMSE
- MAE
- R² Score

---

## 🛠️ 기술 스택

## Backend

- FastAPI
- SQLAlchemy
- Pydantic
- JWT

## 🗄️ Database

- MySQL
- PyMySQL

## Machine Learning

- Pandas
- NumPy
- Scikit-Learn
- XGBoost
- LightGBM
- Optuna
- MLflow
- Joblib

## Frontend

- HTML
- CSS
- JavaScript

---

## ✨ 주요 기능

| 구분 | 기능 | 설명 |
|:---|:---|:---|
| 사용자 | 회원가입·로그인 | JWT 기반 인증 |
| 사용자 | 혼잡도 예측 | 역·날짜·06~23시를 선택해 승객 수와 혼잡도 확인 |
| 사용자 | 관심 역 | 관심 역을 사용자별 DB에 저장·조회·삭제 |
| 사용자 | 예측 기록 | 예측 결과를 사용자별 DB에 저장하고 마이페이지에서 관리 |
| 사용자 | 건의사항 | 관련 역·시간·내용 등록 및 처리 상태 확인 |
| 관리자 | 회원 관리 | 권한·활성 상태·최근 로그인 시간·계정 관리 |
| 관리자 | 건의사항 관리 | 처리전·처리중·처리완료 상태 변경 |
| 관리자 | 행사 관리 | 행사 데이터 등록·조회·삭제 |
| 관리자 | 통계 | 예측 현황, 시간대·월별 통계, 모델 성능 확인 |

---

## 📈 모델 성능

| 모델 | 학습 방식 | RMSLE |
|:---|:---|---:|
| **LightGBM (최종 모델)** | Gradient Boosting | **0.170042** |
| RandomForest | Bagging | 0.175047 |
| XGBoost | Gradient Boosting | 0.181533 |
| LinearRegression | Linear Model | 0.496357 |

LightGBM은 비교 모델 중 가장 낮은 RMSLE를 기록했고,
Validation과 2025 Hold-out 평가 결과를 바탕으로 최종 서비스 모델로 선정했습니다.

<img src="../img/Validation.png" width="700">

<img src="../img/2025_Hold-out.png" width="700">

---

# 🗄️ Database ERD

서울시 지하철 혼잡도 예측 시스템에서 사용하는 데이터베이스 구조입니다.

사용자 정보, 즐겨찾기, 예측 기록을 관리하며 지하철역을 중심으로
생활인구, 상권, 학교, 행사, 시간대별 이용량, 기상 데이터를 통합하여
혼잡도 예측 모델의 학습 및 서비스에 활용합니다.

# ERD

<p align="center">
    <img src="../img/subway_erd.png" width="1100">
</p>

<p align="center">
    <b>서울시 지하철 혼잡도 예측 시스템 데이터베이스 구조</b>
</p>

---

# 사용자 관리

| 테이블 | 설명 | 주요 컬럼                                                                                                                   |
|:---|:---|:------------------------------------------------------------------------------------------------------------------------|
| `user` | 회원 정보 | id, email, hashed_password, name, role, is_active, last_login_at, created_at                                            |
| `favorite_station` | 즐겨찾기 역 | id, user_id(FK), station_id(FK), created_at                                                                             |
| `suggestion` | 사용자 건의사항 | id, user_id(FK), station_id(FK), content, suggestion_time, status, created_at                                           |
| `prediction_history` | 혼잡도 예측 기록 | id, user_id(FK), station_id(FK), predict_date, hour, predicted_count, congestion_level, congestion_ratio, model_version |

---

# 역 기반 데이터

| 테이블 | 설명 | 주요 컬럼 |
|:---|:---|:---|
| `subway_station` | 지하철역 기본 정보 | id, station_name, line, lat, lng |
| `subway_hourly` | 시간대별 승객 수 | id, station_id(FK), use_date, hour, passenger_count |
| `subway_population_processed` | 생활인구 데이터 | id, year, quarter, station_id(FK), 성별·연령별·시간대별 인구 |
| `subway_school_processed` | 학교 수 집계 | id, station_id(FK), elementary_count, middle_count, high_count, university_count |
| `subway_store_processed` | 상권 매출 데이터 | id, year, quarter, station_id(FK), service_name, 요일별·시간대별 매출 |
| `event` | 행사 정보 | id, station_id(FK), event_name, district, start_date, end_date, event_count |

---

# 외부 환경 데이터

| 테이블 | 설명 | 주요 컬럼 |
|:---|:---|:---|
| `weather_processed` | 기상 정보 | id, date, temp, rainfall, wind_speed, humid, snowfall |
| `holidays` | 공휴일 정보 | holiday_date, holiday_name |


---

# 테이블 관계

### 사용자

- `user` **1 : N** `favorite_station`
- `user` **1 : N** `suggestion`
- `user` **1 : N** `prediction_history`

---

### 지하철역

- `subway_station` **1 : N** `favorite_station`
- `subway_station` **1 : N** `suggestion`
- `subway_station` **1 : N** `prediction_history`
- `subway_station` **1 : N** `subway_hourly`
- `subway_station` **1 : N** `subway_population_processed`
- `subway_station` **1 : 1** `subway_school_processed`
- `subway_station` **1 : N** `subway_store_processed`
- `subway_station` **1 : N** `event`

---

# 주요 제약조건

| 테이블 | 제약조건 |
|:---|:---|
| `favorite_station` | UNIQUE(user_id, station_id) |
| `subway_hourly` | UNIQUE(station_id, use_date, hour) |
| `subway_population_processed` | UNIQUE(year, quarter, station_id) |
| `subway_school_processed` | UNIQUE(station_id) |
| `subway_store_processed` | UNIQUE(year, quarter, station_id, service_name) |
| `event` | UNIQUE(station_id, event_name, start_date) |
| `weather_processed` | UNIQUE(date) |

---

---

## 주요 엔드포인트

**회원 / 인증**

| 메서드 | 경로 | 설명 |
| --- | --- | --- |
| POST | `/users/signup` | 회원가입         |
| POST | `/users/login`  | 로그인 (JWT 발급) |
| GET | `/prediction-history/me` | 내 예측 이력 조회 |
| DELETE | `/prediction-history/{history_id}` | 특정 예측 이력 삭제 |
| DELETE | `/prediction-history/me/all` | 전체 예측 이력 삭제 |
<br>

**지하철 / 혼잡도 예측**

| 메서드 | 경로 | 설명 |
| --- | --- | --- |
| GET | `/stations` | 지하철역 목록 및 정보 조회 |
| GET | `/stations/{station_id}/hourly` | 역별 시간대별 혼잡도 데이터 조회 |
| POST | `/subway/predict` | 조건별 지하철 혼잡도 예측 |
| GET | `/api/predict/stations` | 혼잡도 예측 대상 역 목록 조회 |
| POST | `/api/predict` | 날짜 및 시간 조건 기반 혼잡도 예측 |
<br>

**관심역**

| 메서드 | 경로 | 설명 |
| --- | --- | --- |
| GET | `/favorites` | 관심역 목록 조회 |
| POST | `/favorites` | 관심역 추가 |
| DELETE | `/favorites/{favorite_id}` | 관심역 삭제 |
<br>

**건의사항**

| 메서드 | 경로 | 설명 |
| --- | --- | --- |
| POST | `/suggestions` | 건의사항 등록 |
| GET | `/suggestions/me` | 작성한 건의사항 목록 조회 |
<br>

**관리자**

| 메서드 | 경로 | 설명 |
| --- | --- | --- |
| GET | `/admin/stats/summary` | 시스템 대시보드 요약 통계 |
| GET | `/admin/stats/predictions` | 예측 수행 통계 조회 |
| GET | `/admin/stats/model-performance` | AI 모델 성능 지표(MAE/RMSE) 조회 |
| GET | `/admin/stats/holdout-scatter` | 홀드아웃 검증 산점도 데이터 조회 |
| GET | `/admin/stats/daily-turnover` | 일별 이용자 수 및 회전율 통계 |
| GET | `/admin/stats/hourly-congestion` | 시간대별 평균 혼잡도 통계 |
| GET | `/admin/stats/monthly-turnover` | 월별 이용자 수 및 회전율 통계 |
| GET | `/admin/stats/station-issues` | 지하철역별 이슈 현황 조회 |
| GET | `/admin/users` | 회원 목록 조회 |
| PATCH | `/admin/users/{user_id}/role` | 회원 권한 변경 |
| PATCH | `/admin/users/{user_id}/status` | 회원 계정 상태 변경 |
| DELETE | `/admin/users/{user_id}` | 회원 강제 탈퇴/삭제 |
| GET | `/admin/events` | 이벤트 목록 조회 |
| POST | `/admin/events` | 이벤트 등록 |
| DELETE | `/admin/events/{event_id}` | 이벤트 삭제 |
| GET | `/admin/suggestions` | 전체 건의사항 목록 조회 |
| PATCH | `/admin/suggestions/{suggestion_id}` | 건의사항 처리 상태 변경 |
<br>

**기본 페이지 라우트**

| 메서드 | 경로 | 설명 |
| --- | --- | --- |
| GET | `/` | 메인페이지 |
| GET | `/predict` | 혼잡도 예측 화면 |
| GET | `/mypage` | 마이페이지 화면 |
| GET | `/admin` | 관리자 대시보드 화면 |

---

# 서비스 화면

### 메인 화면



---

### 예측 화면



---

### 예측 결과



---

### 관리자 페이지



---

# 팀 전체 회고록

## 잘한 점 (공통)

- 팀원별로 역할을 분담하여 맡은 업무를 성실하게 수행함
- 다양한 머신러닝 모델을 구현하고 동일한 데이터셋에서 성능을 비교·분석함
- Optuna를 활용하여 하이퍼파라미터 튜닝을 자동화하고 모델 성능을 향상시킴
- FastAPI, MySQL, 머신러닝 모델을 연동하여 실제 웹 서비스 형태로 구현함
- 사용자와 관리자를 구분한 기능 및 직관적인 UI를 구현하여 서비스 완성도를 높임

---

## 잘한 점 (Machine Learning)

- 데이터 누수를 방지하기 위해 과거 데이터 기반 Feature Engineering을 적용함
- 시간대, 요일, 역별 패턴 등을 분석하는 EDA를 수행하여 데이터 특성을 파악함
- 다양한 회귀 모델을 비교하고 지속적인 튜닝을 통해 예측 성능을 개선함
- Validation 및 Hold-out 평가를 통해 모델의 일반화 성능을 검증함
- 최종적으로 LightGBM 모델을 선정하여 서비스에 적용함

---

## 잘한 점 (Frontend & Backend)

- 2호선을 상징하는 색상(#00B140)을 활용하여 통일감 있는 UI를 구현함
- JWT 기반 로그인 및 사용자 인증 기능을 구현함
- 관심 역, 예측 기록, 건의사항 등 사용자 기능을 모두 DB 기반으로 구현함
- 관리자 페이지에서 회원 관리, 건의사항 처리, 이벤트 관리 및 통계 조회 기능을 구현함
- 데스크톱과 모바일 환경을 고려한 반응형 UI를 적용함

---

## 아쉬운 점

- 프로젝트 기간의 한계로 실시간 데이터(기상, 운행 정보 등)를 서비스에 반영하지 못함
- 관리자 페이지 일부 UI가 모바일 환경에서 최적화되지 않은 부분이 존재함
- Docker 및 CI/CD 환경까지 구축하지 못함

---

## 다음 프로젝트에 적용할 것

- 비밀번호 변경 및 계정 관리 기능
- 사용자가 건의사항을 수정·삭제할 수 있는 기능
- 통계 대시보드 카드 클릭 시 상세 화면 이동 기능
- Docker 기반 컨테이너 배포
- CI/CD 자동 배포 환경 구축

---

## 팀원별 실험 기록

| 팀원       | 담당 모델 | 주요 내용 |
|----------|-----------|-----------|
| **서동명**  | 모델 비교 및 최종 튜닝 | LinearRegression, RandomForest, XGBoost, LightGBM 모델의 성능을 비교하고 추가적인 하이퍼파라미터 튜닝 및 성능 보정을 수행하여 최종 모델 선정에 기여 |
| **김민지**  | LinearRegression | 선형 회귀 모델 구현 및 성능 분석, 규제 기반 파라미터 실험 |
| **김지수**  | RandomForest | RandomForest 모델 구현 및 Optuna 기반 하이퍼파라미터 튜닝 |
| **김태환**  | XGBoost | XGBoost 모델 구현 및 하이퍼파라미터 최적화 |
| **전지웅**  | LightGBM | LightGBM 모델 구현 및 하이퍼파라미터 튜닝을 통해 최종 서비스 모델 개발 |

---

### 📈 모델 성능 비교

| 모델 | 학습 방식 | RMSLE |
|------|-----------|-------:|
| **LightGBM (최종 모델)** | Boosting | **0.170042** |
| RandomForest | Bagging | 0.175047 |
| XGBoost | Boosting | 0.181533 |
| LinearRegression | 단일 모델 | 0.496357 |

---

# 향후 개선 사항

- 실시간 운행 정보 반영
- Docker 기반 배포
- CI/CD 구축
- Transformer 기반 시계열 모델 비교
- 예측 결과 시각화 기능 강화

---

# 📷 Swagger 화면
<table>
  <tbody>
    <tr>
      <td align="center"><img src="../img/subway.jpg" width="400"></td>
      <td>
        <b>지하철 기본정보</b>
        <ul>
          <li>전체 지하철역 목록 조회 및 역별 시간대별 혼잡도 데이터 제공</li>
          <li>지하철역 혼잡도 예측 요청 처리</li>
        </ul>
      </td>
    </tr>
    <tr>
      <td align="center"><img src="../img/user.jpg" width="350"></td>
      <td>
        <b>사용자 정보 및 인증</b>
        <ul>
          <li>신규 회원가입 (<code>/users/signup</code>) 및 로그인/JWT 발급 (<code>/users/login</code>)</li>
          <li>내 혼잡도 예측 이력 조회 (<code>GET /prediction-history/me</code>)</li>
          <li>개별 및 전체 예측 이력 삭제 (<code>DELETE /prediction-history/...</code>)</li>
        </ul>
      </td>
    </tr>
    <tr>
      <td align="center"><img src="../img/admin1.jpg" width="400"></td>
      <td>
        <b>관리자 정보 (통계 및 모니터링)</b>
        <ul>
          <li>시스템 요약, 모델 성능 지표(MAE/RMSE), 시간대별/일별/월별 혼잡도 통계 조회</li>
          <li>홀드아웃 검증 산점도 및 역사 이슈 현황 모니터링</li>
        </ul>
      </td>
    </tr>
    <tr>
      <td align="center"><img src="../img/admin2.jpg" width="400"></td>
      <td>
        <b>관리자 데이터 관리</b>
        <ul>
          <li>사용자 권한/상태 변경 및 계정 삭제</li>
          <li>공지사항/이벤트 등록 및 삭제, 사용자 건의사항 처리 상태 변경</li>
        </ul>
      </td>
    </tr>
    <tr>
      <td align="center"><img src="../img/predict2.jpg" width="400"></td>
      <td>
        <b>혼잡도 예측</b>
        <ul>
          <li>예측 대상 지하철역 목록 조회</li>
          <li>날짜 및 시간 조건 기반의 미래 혼잡도 예측 API</li>
        </ul>
      </td>
    </tr>
    <tr>
      <td align="center"><img src="../img/suggestions.jpg" width="400"></td>
      <td>
        <b>건의사항</b>
        <ul>
          <li>사용자 건의사항 작성 및 제출</li>
          <li>내가 작성한 건의사항 목록 조회</li>
        </ul>
      </td>
    </tr>
    <tr>
      <td align="center"><img src="../img/favorites.jpg" width="400"></td>
      <td>
        <b>관심역</b>
        <ul>
          <li>즐겨찾기(관심 역) 목록 조회, 추가 및 삭제 기능</li>
        </ul>
      </td>
    </tr>
    <tr>
      <td align="center"><img src="../img/default.jpg" width="400"></td>
      <td>
        <b>기본값 (페이지 라우트)</b>
        <ul>
          <li>관리자 대시보드, 예측 페이지, 마이페이지, 메인(Index) 웹 페이지 라우팅</li>
        </ul>
      </td>
    </tr>
  </tbody>
</table>

---


---------------------------------------------------------------------------------------------------------------------

# 서울 지하철 시간대별 승객 수 예측 시스템

> 공공데이터와 머신러닝을 활용한 서울 지하철 2호선 시간대별 승객 수 예측 웹 서비스

- **서비스** : https://subproject-production.up.railway.app
- **Swagger** : https://subproject-production.up.railway.app/docs

---

# 목차 (Part 1)

1. 프로젝트 소개
2. 프로젝트 목표
3. 프로젝트 특징
4. 서비스 흐름도
5. 시스템 아키텍처
6. 프로젝트 구조
7. 기술 스택
8. 데이터 구성

---

# 프로젝트 소개

서울 지하철 승하차 데이터와 생활인구, 상권, 학교, 행사, 공휴일, 기상 데이터를 통합하여 시간대별 승객 수를 예측하는 머신러닝 서비스입니다.

최종 서비스 모델은 **LightGBM**이며 FastAPI와 MySQL을 이용해 웹 서비스로 구현했습니다.

---

# 프로젝트 목표

- 시간대별 승객 수 예측
- 혼잡도 예측 서비스 제공
- 다양한 외부 데이터 통합
- 시계열 데이터 누수 방지
- 모델 비교 및 Optuna 최적화
- MLflow 기반 실험 관리
- FastAPI 기반 예측 API 구축

---

# 프로젝트 특징

- 2호선 기반 서비스
- JWT 인증
- 사용자별 예측 기록 DB 저장
- 관심 역 및 건의사항 DB 관리
- 관리자 전용 기능 제공
- Railway 배포

---

# 서비스 흐름도

> <img src="../img/Seee.png" width="850">

```text
사용자
 ↓
역 · 날짜 · 시간 선택
 ↓
FastAPI
 ↓
LightGBM 예측
 ↓
혼잡도 계산
 ↓
결과 반환 및 DB 저장
```

---

# 시스템 아키텍처

```text
공공데이터
 ↓
MySQL
 ↓
Feature Engineering
 ↓
LightGBM
 ↓
FastAPI
 ↓
Frontend
```

---

# 프로젝트 구조

```text
auth/
database/
data/
ml/
models/
routers/
schemas/
static/
templates/
```

---

# 🛠 기술 스택

## Backend
- Python
- FastAPI
- SQLAlchemy
- JWT
- Pydantic

## Database
- MySQL
- PyMySQL

## Machine Learning
- Pandas
- NumPy
- Scikit-learn
- LightGBM
- RandomForest
- XGBoost
- Optuna
- MLflow

## Frontend
- HTML
- CSS
- JavaScript
- Bootstrap

## Deploy
- Railway
- GitHub

---

# 데이터 구성

| 데이터 | 설명 |
|---------|------|
| 지하철 승하차 | 시간대별 승객 수 |
| 생활인구 | 성별·연령·시간대 생활인구 |
| 상권 | 요일·시간대 매출 |
| 학교 | 학교 데이터 |
| 행사 | 행사 정보 |
| 공휴일 | 공휴일 여부 |
| 기상 | 기온·강수량 등 |

---

# Exploratory Data Analysis (EDA)

모델 학습 전 데이터의 특성을 파악하기 위해 EDA를 수행하였다.

---

## 분석 항목

### 1. 시간대별 평균 승객 수

> (이미지 추가 예정)

- 출퇴근 시간대 승객 수 증가 확인
- 심야 시간 이용객 감소 확인

---

### 2. 요일별 평균 승객 수

> (이미지 추가 예정)

- 평일과 주말 이용 패턴 차이 분석

---

### 3. 역별 평균 승객 수

> (이미지 추가 예정)

- 주요 환승역 이용량 확인

---

### 4. Correlation Heatmap

> (이미지 추가 예정)

- Feature 간 상관관계 분석

---

# 데이터 파이프라인

```text
공공데이터 수집
        │
MySQL 저장
        │
데이터 정제
        │
외부 데이터 병합
        │
Feature Engineering
        │
학습 데이터 생성
        │
모델 학습
        │
FastAPI 서비스
```

---

# Feature Engineering

모델이 시간대별 승객 수의 패턴을 효과적으로 학습할 수 있도록
원본 데이터와 외부 데이터를 결합하고, 시간적 특성과 지역 특성을 반영한
피처를 생성하였다.

---

## 전체 Feature 생성 과정

```text
지하철 승하차 데이터
        │
        ├── 날짜 정보 생성
        ├── 공휴일 데이터 병합
        ├── 기상 데이터 병합
        ├── 상권 데이터 병합
        ├── 생활인구 데이터 병합
        ├── 행사 데이터 병합
        ├── 학교 데이터 병합
        └── 역명 정규화
                │
                ▼
      Feature Engineering
                │
                ▼
       머신러닝 학습 데이터 생성
```

---

## 생성한 Feature

### 1. 기본 정보

| Feature | 설명 |
|----------|------|
| station_id | 역 ID |
| station_name | 역명 |
| use_date | 이용 날짜 |
| hour | 시간(06~23시) |
| passenger_count | 예측 대상(Target) |

---

### 2. 날짜 Feature

시간적인 패턴을 학습하기 위해 날짜 정보를 생성하였다.

| Feature | 설명 |
|----------|------|
| year | 연도 |
| quarter | 분기 |
| month | 월 |
| day | 일 |
| day_of_week | 요일 |
| week_of_year | 연중 주차 |
| is_weekend | 주말 여부 |
| is_holiday | 공휴일 여부 |

---

### 3. 기상 Feature

날씨 변화가 지하철 이용객 수에 영향을 줄 것으로 가정하여 추가하였다.

| Feature | 설명 |
|----------|------|
| temp | 평균 기온 |
| rainfall | 강수량 |
| humid | 습도 |
| wind_speed | 풍속 |
| snowfall | 적설량 |

---

### 4. 상권(매출) Feature

역 주변 상권 규모와 시간대별 소비 패턴을 반영하였다.

#### 요일별 매출

- mon_sales
- tue_sales
- wed_sales
- thu_sales
- fri_sales
- sat_sales
- sun_sales

#### 시간대별 매출

- sales_00_06
- sales_06_11
- sales_11_14
- sales_14_17
- sales_17_21
- sales_21_24

#### 기타

- weekday_sales
- weekend_sales

---

### 5. 생활인구 Feature

생활인구 규모와 연령 분포가 지하철 이용량에 영향을 줄 것으로 가정하였다.

#### 전체 인구

- total_population

#### 성별

- male_population
- female_population

#### 연령별

- age_10
- age_20
- age_30
- age_40
- age_50
- age_60_above

#### 시간대별 생활인구

- population_00_06
- population_06_11
- population_11_14
- population_14_17
- population_17_21
- population_21_24

#### 요일별 생활인구

- mon_population
- tue_population
- wed_population
- thu_population
- fri_population
- sat_population
- sun_population

---

### 6. 행사 Feature

행사 개최 시 특정 역의 승객 수 증가를 반영하기 위해 생성하였다.

| Feature | 설명 |
|----------|------|
| event_count | 행사 개수 |
| is_event_day | 행사 여부(0/1) |

---

### 7. 학교 Feature

등·하교 시간대 이용객 증가를 반영하기 위해 학교 데이터를 활용하였다.

| Feature | 설명 |
|----------|------|
| elementary_count | 초등학교 수 |
| middle_count | 중학교 수 |
| high_count | 고등학교 수 |
| university_count | 대학교 수 |
| total_school_count | 전체 학교 수 |

---

### 8. 역명 정규화

데이터셋마다 역명이 서로 다르게 표기되는 문제를 해결하기 위해
모든 역명을 프로젝트 표준 형식으로 통일하였다.

예시

- 잠실(송파구청) → 잠실역
- 구로디지털단지 → 구로디지털단지역
- 홍대입구 → 홍대입구역

또한 프로젝트에서는 **2호선 주요 10개 역**만을 대상으로 학습 데이터를 구축하였다.

---

## Feature Engineering 요약

| Feature Group | Feature 수 |
|---------------|-----------:|
| 기본 정보 | 5 |
| 날짜 정보 | 8 |
| 기상 | 5 |
| 상권 | 15 |
| 생활인구 | 16 |
| 행사 | 2 |
| 학교 | 5 |
| **Total** | **56개 Feature + Target** |

---

## Feature Engineering 효과

- 다양한 공공데이터와 외부 데이터를 통합하여 모델 입력 정보를 확장
- 시간적 특성과 지역적 특성을 함께 반영
- 공휴일·행사·기상 등 외부 환경 요인을 고려한 예측 가능
- 역별 특성과 주변 환경을 함께 학습하여 일반화 성능 향상

---

# 머신러닝 파이프라인

## 데이터 분할 전략

본 프로젝트는 시계열(Time Series) 데이터를 사용하므로 데이터를 무작위(Random)로 섞지 않고 날짜순으로 분할하였다.

```text
과거 ------------------------------------------------------------▶ 미래

Train                Validation                 2025 Hold-out
모델 학습             모델 비교 및 튜닝            최종 일반화 성능 평가
```

### 분할 원칙

- Train 데이터로 모델 학습
- Validation 데이터로 모델 비교 및 Optuna 튜닝
- 2025 Hold-out 데이터로 최종 성능 검증
- 미래 데이터가 과거 Feature 생성에 사용되지 않도록 과거 통계 기반 Feature만 생성

---

## 데이터 누수(Data Leakage) 방지

시계열 예측에서는 미래 정보가 학습 과정에 포함되면 실제 서비스보다 과도하게 높은 성능이 나타날 수 있다.

이를 방지하기 위해 다음 원칙을 적용하였다.

- 날짜순 데이터 분할
- 과거 데이터 기반 통계 Feature 생성
- Validation 및 Hold-out 데이터는 학습에 사용하지 않음

---

# 가설 수립 및 검증

모델 개발 전 승객 수에 영향을 줄 것으로 예상되는 요인을 가설로 정의하고,
EDA 및 Feature Engineering을 통해 검증하였다.

| 번호 | 가설 | 검증 데이터 | 반영 결과 |
|------|------|-------------|-----------|
| H1 | 출퇴근 시간에는 승객 수가 증가한다. | 시간대 | ✔ 반영 |
| H2 | 평일과 주말의 이용 패턴은 다르다. | 요일, 주말 여부 | ✔ 반영 |
| H3 | 역마다 기본 이용량이 다르다. | 역별 통계 | ✔ 반영 |
| H4 | 공휴일에는 이용 패턴이 달라진다. | 공휴일 | ✔ 반영 |
| H5 | 행사 개최 시 승객 수가 증가한다. | 행사 정보 | ✔ 반영 |
| H6 | 생활인구가 많을수록 이용객도 증가한다. | 생활인구 | ✔ 반영 |
| H7 | 상권 규모는 이용량과 관계가 있다. | 상권 매출 | ✔ 반영 |
| H8 | 학교 주변은 등·하교 시간 영향이 있다. | 학교 데이터 | ✔ 반영 |
| H9 | 시간과 요일은 순환 패턴을 가진다. | 시간 Feature | 실험 예정 |
| H10 | 기상 조건은 이용량에 영향을 준다. | 기상 데이터 | 비교 실험 |

---

## 가설 검증 결과

- 시간대와 요일은 승객 수 변화에 큰 영향을 주는 핵심 변수로 확인되었다.
- 생활인구와 상권 데이터는 역별 수요 특성을 설명하는 데 도움이 되었다.
- 공휴일과 행사 정보는 특정 날짜의 수요 변화를 설명하는 Feature로 활용되었다.
- 학교 데이터는 일부 시간대 예측 성능 향상에 기여하였다.
- 기상 데이터는 비교 실험 대상으로 포함하여 성능 변화를 확인하였다.

---

# Machine Learning

## 모델 개발 과정

```text
Baseline 구축
      │
Linear Regression
      │
RandomForest
      │
XGBoost
      │
LightGBM
      │
Optuna Hyperparameter Tuning
      │
Validation 비교
      │
2025 Hold-out 검증
      │
최종 LightGBM 선정
      │
FastAPI 서비스 적용
```

---

# Baseline 모델 비교

> (튜닝 전 성능 이미지 추가 예정)

| 모델 | 특징 | 비고 |
|------|------|------|
| LinearRegression | 선형 회귀 | Baseline |
| RandomForest | Bagging | 비선형 학습 |
| XGBoost | Gradient Boosting | 고성능 부스팅 |
| LightGBM | Gradient Boosting | 최종 서비스 모델 |

---

# ⚙Optuna Hyperparameter Tuning

Optuna를 활용하여 RandomForest, XGBoost, LightGBM의 하이퍼파라미터를 자동 탐색하였다.

```text
Trial 생성
    ↓
모델 학습
    ↓
Validation 평가
    ↓
RMSLE 계산
    ↓
Best Parameter 선택
```

## 주요 튜닝 파라미터

- n_estimators
- learning_rate
- num_leaves
- max_depth
- min_child_samples
- subsample
- colsample_bytree
- reg_alpha
- reg_lambda

---

# Optuna 적용 전·후 비교

> (MLflow 결과 추가 예정)

| 모델 | Before | After | 향상 |
|------|-------:|------:|------:|
| RandomForest | (추가 예정) | 0.175047 | - |
| XGBoost | (추가 예정) | 0.181533 | - |
| LightGBM | (추가 예정) | **0.170042** | - |

---

# 최종 모델 선정

LightGBM을 최종 서비스 모델로 선정하였다.

선정 이유

- 가장 낮은 RMSLE
- 빠른 학습 속도
- 빠른 추론 속도
- 일반화 성능 우수
- Feature Importance 제공
- FastAPI 서비스 적용 적합

---

# Feature Importance

> (LightGBM Feature Importance 이미지 추가 예정)

---

# SHAP Analysis

> (SHAP Summary Plot 추가 예정)

---

# Validation & Hold-out

Validation과 2025 Hold-out 데이터를 이용하여 모델의 일반화 성능을 검증하였다.

> <img src="../img/Validation.png" width="700">

> <img src="../img/2025_Hold-out.png" width="700">

---

# 최종 모델 성능

| 모델 | RMSLE |
|------|------:|
| **LightGBM** | **0.170042** |
| RandomForest | 0.175047 |
| XGBoost | 0.181533 |
| LinearRegression | 0.496357 |

---

# 🗄 Database

## 데이터베이스 설계 목적

사용자 기능과 머신러닝 서비스를 안정적으로 운영하기 위해 관계형 데이터베이스(MySQL)를 구축하였다.

- 사용자별 데이터 관리
- 머신러닝 학습 데이터 관리
- 서비스 운영 데이터 관리
- 관리자 기능 지원

---

## ERD

> <img src="../img/2025_Hold-out.png" width="700">

---

## 주요 테이블

### 사용자

| 테이블 | 설명 |
|---------|------|
| user | 회원 정보 |
| favorite_station | 관심 역 |
| prediction_history | 예측 기록 |
| suggestion | 건의사항 |

### 지하철

| 테이블 | 설명 |
|---------|------|
| subway_station | 역 정보 |
| subway_hourly | 시간대 승객수 |

### 외부 데이터

- holidays
- event
- subway_population_processed
- subway_store_processed
- subway_school_processed
- weather_processed

---

# Swagger

FastAPI에서 자동 생성되는 API 문서를 활용하였다.

- 회원가입
- 로그인(JWT)
- 예측 API
- 관심 역
- 건의사항
- 관리자 API

> <table>
  <tbody>
    <tr>
      <td align="center"><img src="../img/subway.jpg" width="400"> <img src="../img/user.jpg" width="350"> <img src="../img/admin1.jpg" width="400"> <img src="../img/admin2.jpg" width="400"> <img src="../img/predict2.jpg" width="400"> <img src="../img/suggestions.jpg" width="400"> <img src="../img/favorites.jpg" width="400"> <img src="../img/default.jpg" width="400"></td>
      <td>
        <b>지하철 기본정보</b>
        <ul>
          <li>전체 지하철역 목록 조회 및 역별 시간대별 혼잡도 데이터 제공</li>
          <li>지하철역 혼잡도 예측 요청 처리</li>
        </ul>
      </td>
    </tr>
    <tr>
      <td align="center"><img src="../img/user.jpg" width="350"> <img src="../img/admin1.jpg" width="400"> <img src="../img/admin2.jpg" width="400"> <img src="../img/predict2.jpg" width="400"> <img src="../img/suggestions.jpg" width="400"> <img src="../img/favorites.jpg" width="400"> <img src="../img/default.jpg" width="400"></td>
      <td>
        <b>사용자 정보 및 인증</b>
        <ul>
          <li>신규 회원가입 (<code>/users/signup</code>) 및 로그인/JWT 발급 (<code>/users/login</code>)</li>
          <li>내 혼잡도 예측 이력 조회 (<code>GET /prediction-history/me</code>)</li>
          <li>개별 및 전체 예측 이력 삭제 (<code>DELETE /prediction-history/...</code>)</li>
        </ul>
      </td>
    </tr>
    <tr>
      <td align="center"><img src="../img/admin1.jpg" width="400"> <img src="../img/admin2.jpg" width="400"> <img src="../img/predict2.jpg" width="400"> <img src="../img/suggestions.jpg" width="400"> <img src="../img/favorites.jpg" width="400"> <img src="../img/default.jpg" width="400"></td>
      <td>
        <b>관리자 정보 (통계 및 모니터링)</b>
        <ul>
          <li>시스템 요약, 모델 성능 지표(MAE/RMSE), 시간대별/일별/월별 혼잡도 통계 조회</li>
          <li>홀드아웃 검증 산점도 및 역사 이슈 현황 모니터링</li>
        </ul>
      </td>
    </tr>
    <tr>
      <td align="center"><img src="../img/admin2.jpg" width="400"> <img src="../img/predict2.jpg" width="400"> <img src="../img/suggestions.jpg" width="400"> <img src="../img/favorites.jpg" width="400"> <img src="../img/default.jpg" width="400"></td>
      <td>
        <b>관리자 데이터 관리</b>
        <ul>
          <li>사용자 권한/상태 변경 및 계정 삭제</li>
          <li>공지사항/이벤트 등록 및 삭제, 사용자 건의사항 처리 상태 변경</li>
        </ul>
      </td>
    </tr>
    <tr>
      <td align="center"><img src="../img/predict2.jpg" width="400"> <img src="../img/suggestions.jpg" width="400"> <img src="../img/favorites.jpg" width="400"> <img src="../img/default.jpg" width="400"></td>
      <td>
        <b>혼잡도 예측</b>
        <ul>
          <li>예측 대상 지하철역 목록 조회</li>
          <li>날짜 및 시간 조건 기반의 미래 혼잡도 예측 API</li>
        </ul>
      </td>
    </tr>
    <tr>
      <td align="center"><img src="../img/suggestions.jpg" width="400"> <img src="../img/favorites.jpg" width="400"> <img src="../img/default.jpg" width="400"> </td>
      <td>
        <b>건의사항</b>
        <ul>
          <li>사용자 건의사항 작성 및 제출</li>
          <li>내가 작성한 건의사항 목록 조회</li>
        </ul>
      </td>
    </tr>
    <tr>
      <td align="center"><img src="../img/favorites.jpg" width="400"> <img src="../img/default.jpg" width="400"></td>
      <td>
        <b>관심역</b>
        <ul>
          <li>즐겨찾기(관심 역) 목록 조회, 추가 및 삭제 기능</li>
        </ul>
      </td>
    </tr>
    <tr>
      <td align="center"><img src="../img/default.jpg" width="400"></td>
      <td>
        <b>기본값 (페이지 라우트)</b>
        <ul>
          <li>관리자 대시보드, 예측 페이지, 마이페이지, 메인(Index) 웹 페이지 라우팅</li>
        </ul>
      </td>
    </tr>
  </tbody>
</table>

---

# 서비스 화면

## 메인

> <img src="../img/main.jpg" width="700">

## 예측

> <img src="../img/predict.jpg" width="700">

## 예측결과 

> <img src="../img/predict_play.jpg" width="700">

## 마이페이지

> <img src="../img/mypage.png" width="700">

## 관리자

> <img src="../img/admin.jpg" width="700">

---

# 트러블슈팅

| 문제 | 원인 | 해결 | 결과 |
|------|------|------|------|
| 데이터 누수 | 무작위 분할 | 시계열 분할 | 일반화 성능 향상 |
| 역명 불일치 | 데이터셋 표기 차이 | 역명 정규화 | Join 성공 |
| localStorage 저장 | 사용자 구분 불가 | MySQL DB 저장 | 사용자별 관리 |
| JWT 401 | 만료 토큰 | 재로그인 및 Bearer | 정상 인증 |
| suggestion_time 오류 | ORM과 DB 불일치 | 테이블 재생성 | 컬럼 생성 |
| last_login_at NULL | 저장 코드 없음 | 로그인 시 DB 저장 | 최근 로그인 확인 |
| Railway DB 연결 실패 | 환경변수 누락 | 환경변수 수정 | 정상 배포 |

---

## 개선 결과

- LocalStorage → MySQL 전환
- 사용자별 데이터 분리
- 관리자 상태 실시간 반영
- 시계열 데이터 누수 방지
- Optuna 최적화
- MLflow 실험 관리
- Railway 배포 완료

---

# 팀 회고

## 잘한 점

- 다양한 회귀 모델 비교
- Optuna 기반 자동 튜닝
- FastAPI + LightGBM 서비스 구현
- 사용자/관리자 기능 구현
- DB 기반 서비스 구조 구축

## 아쉬운 점

- 프로젝트 기간 부족
- 모바일 UI 일부 개선 필요
- 실시간 데이터 미적용

---

# 향후 개선

- 실시간 데이터 수집
- 자동 재학습
- Docker
- GitHub Actions(CI/CD)
- Redis Cache
- SHAP 분석 고도화
- Transformer 기반 모델 비교

---

# 프로젝트 Timeline

```text
1주차
데이터 수집 및 DB 구축
        │
2주차
EDA 및 Feature Engineering
        │
3주차
모델 비교
        │
4주차
Optuna 튜닝
        │
5주차
FastAPI 서비스 개발
        │
6주차
Railway 배포
```



