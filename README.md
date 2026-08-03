# 🚇 서울 지하철 시간대별 승객 수 예측 시스템

> 서울 지하철 2호선 주요 10개 역의 시간대별 승객 수를 예측하고 혼잡도를 제공하는 FastAPI 기반 웹 서비스

- **서비스**: https://subproject-production.up.railway.app
- **Swagger**: https://subproject-production.up.railway.app/docs
- **최종 모델**: LightGBM v10
- **서비스 입력 시간**: 06:00~23:00

# 📌 프로젝트 소개

출퇴근 시간, 공휴일, 행사 및 주변 상권 특성에 따라 지하철역의 이용량은 크게 달라진다.
본 프로젝트는 서울시 지하철 승하차 데이터에 공휴일, 날씨, 상권 매출, 생활인구, 행사, 학교 데이터를 결합해 **역·날짜·시간 단위 승객 수**를 예측한다.

모델 학습에는 **2022~2024년** 데이터를 사용하고, 학습과 튜닝에 사용하지 않은 2025년 전체 데이터를 최종 Hold-out으로 분리했다. 서비스에서는 사용자가 **역·날짜·06~23시를** 선택하면 LightGBM 모델이 승객 수를 예측하고, 결과와 혼잡도 정보를 사용자별 예측 기록에 저장한다.

최종적으로 LightGBM 모델을 FastAPI와 연동하여
웹에서 실시간 승객 수 예측 서비스를 구현하였다.

## 대상 역

| 구분 | 역 |
|:---|:---|
| 2호선 주요 10개 역 | 잠실역, 홍대입구역, 강남역, 구로디지털단지역, 신림역, 삼성역, 성수역, 선릉역, 을지로입구역, 신도림역 |

---

# 🎯 프로젝트 목표

- 시간대별 승객 수 회귀 예측
- 시간 순서를 보존한 Train·Validation·Hold-out 검증
- 외부 데이터와 과거 이용 통계를 활용한 Feature Engineering
- LinearRegression, RandomForest, XGBoost, LightGBM 및 앙상블 비교
- Optuna 기반 모델별 하이퍼파라미터 최적화
- MLflow 기반 실험 파라미터와 평가 지표 기록
- FastAPI와 MySQL 기반 사용자·관리자 서비스 구현
- Railway 배포

---

---

## 👥 팀원 소개

| 이름 | 역할 | 담당         | GitHub |
|:---|:---|:-----------|:---|
| **서동명** | 팀장 | 풀스택 · 머신러닝 | [@tjehdaud01](https://github.com/tjehdaud01) |
| **김민지** | 팀원 | 프론트엔드 · PPT  | [@gimm00999](https://github.com/gimm00999) |
| **김지수** | 팀원 | 프론트엔드      | [@mister1321](https://github.com/mister1321) |
| **김태환** | 팀원 | DB · API   | [@deartoms44](https://github.com/deartoms44) |
| **전지웅** | 팀원 | 관리자 · 백엔드  | [@junjiwoong52](https://github.com/junjiwoong52) |

---

# 👥 팀 회고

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

---

## 📝 프로젝트 소감

<!-- 팀원 각자 작성해주세요 -->

### 👤 서동명 (팀장)
- 처음에는 팀장이라는 막중한 임무와 책임감이라는 무게에 짓눌려 부담감이라는 보이지 않는 족쇄에 이끌리는 듯한 느낌이 들었지만 책임감을 가지고 성실히 본인에 자리에서 제 등 뒤를 든든히 버텨주는 버팀목 같이 좋은 팀원들이 제 부담감을 함께 나눠들어줬으며 프로젝트를 진행하며 많은 고난과 역경이 생겨도 누구 하나 짜증 내는 일 없이 서로를 위로해주고 웃으며 일절의 불화 없이 즐겁게 프로젝트를 마무리 할 수 있게 되어 정말 뜻 깊은 시간이였습니다. 

### 👤 김민지
-

### 👤 김지수
- 이번 중간 팀 프로젝트를 통해 개발은 혼자 하는 것이 아니라 팀원들과 협력하는 과정이 중요하다는 것을 배웠다. 비록 기간이 짧았지만, 지금까지 배웠던 것을 팀 프로젝트에 활용하게 되면서 팀원끼리의 협동심과 실무 경험을 쌓을 수 있게 됐고, 프로젝트를 완수하면서 나온 결과물을 보면서 보람찼다고 생각한다.

### 👤 김태환
-

### 👤 전지웅
- 이번 프로젝트를 통해 그동안 배운 내용을 직접 경험해보며 활용 방법을 다시 떠올리게 되었고 팀원들과 소통하여 문제를 해결해 나가며 협동심을 기를 수 있었습니다.
- 
---

# ✨ 주요 기능

| 구분 | 기능 | 저장 방식 |
|:---|:---|:---|
| 사용자 | 회원가입·로그인 및 JWT 인증 | MySQL |
| 사용자 | 역·날짜·시간 기반 승객 수 및 혼잡도 예측 | MySQL |
| 사용자 | 관심 역 추가·조회·삭제 | MySQL |
| 사용자 | 사용자별 예측 기록 조회·삭제 | MySQL |
| 사용자 | 관련 역·시간을 포함한 건의사항 등록 및 상태 조회 | MySQL |
| 관리자 | 회원 권한·활성 상태·최근 로그인 관리 | MySQL |
| 관리자 | 행사 등록·조회·삭제 | MySQL |
| 관리자 | 건의사항 처리전·처리중·처리완료 변경 | MySQL |
| 관리자 | 예측·시간대·월별·Hold-out 통계 조회 | MySQL·CSV |

---

# 🔄 서비스 흐름
<img src="img/Seee.png" width="850">

```text
사용자
  ↓
역 · 날짜 · 시간(06~23시) 선택
  ↓
FastAPI /api/predict
  ↓
DB에서 해당 시점의 외부 데이터 조회
  ↓
ml/preprocess.py 공통 전처리
  ↓
LightGBM v10 추론
  ↓
expm1 역변환 및 음수값 0 보정
  ↓
승객 수 · 혼잡도 반환
  ↓
prediction_history 사용자별 저장
```

---

# 🏗️ 시스템 아키텍처

```text
서울시·공공 외부 데이터
 ├─ 지하철 승하차
 ├─ 공휴일·기상
 ├─ 생활인구·상권
 └─ 행사·학교
        ↓
수집·정규화·DB 적재
        ↓
MySQL
        ↓
training_data.py
62개 원본·병합 컬럼 / 290,522행 조회
        ↓
subway_ml.ipynb
시간 파생변수 + 과거 통계 피처
        ↓
47개 최종 모델 Feature
        ↓
Optuna + MLflow
        ↓
LightGBM v10 artifact
        ↓
FastAPI + HTML/CSS/JavaScript
```

---

# 📂 프로젝트 구조

```text
subway_project/
├── auth/                       # JWT, 비밀번호 해시, 인증 의존성
├── data/
│   ├── collect/                # 역 정보 수집
│   ├── config/stations.py      # 대상 10개 역 및 역명·상권·학교 매핑
│   ├── insert/                 # 지하철·공휴일·날씨·상권·인구·행사·학교 적재
│   ├── processed/training_data.py
│   └── raw/                    # CSV 원본
├── database/                   # SQLAlchemy 엔진·세션·Base
├── experiment_results/         # H1~H5 검증 결과 CSV
├── ml/
│   ├── baseline/               # 팀원별·버전별 실험 노트북
│   ├── prediction_data.py      # 서비스 입력 데이터 조회
│   ├── preprocess.py           # 학습·서비스 공통 Feature 생성
│   ├── predictor.py            # 모델 로딩·추론
│   ├── subway_ml.ipynb         # 최종 모델 학습
│   └── mlflow.db
├── models/models.py            # SQLAlchemy ORM
├── models_pkl/
│   ├── subway_final_model.pkl
│   ├── subway_final_model_v10.pkl
│   └── subway_2025_holdout_predictions.csv
├── routers/                    # user, predict, subway, favorite, suggestion, admin
├── schemas/                    # Pydantic Request·Response
├── static/                     # CSS·JavaScript·인증 화면
├── templates/                  # index, predict, mypage, admin
├── main.py
└── requirements.txt
```

---

# 🛠️ 기술 스택

| 영역 | 기술 |
|:---|:---|
| Backend | Python, FastAPI 0.115.12, Uvicorn, Pydantic |
| Authentication | PyJWT, pwdlib·Argon2, bcrypt |
| Database | MySQL, SQLAlchemy 2.0.41, PyMySQL |
| Machine Learning | Pandas, NumPy, Scikit-learn, LightGBM, XGBoost |
| Optimization | Optuna |
| Experiment Tracking | MLflow |
| Model Serialization | Joblib |
| Frontend | HTML, CSS, JavaScript |
| Deployment | Railway, Gunicorn |
| Collaboration | Git, GitHub |

---

# 📊 데이터 구성

최종 노트북 출력 기준으로 2022-01-01부터 2025-12-31까지 **290,522행 × 62열**의 역·날짜·시간 단위 학습 데이터를 조회했다. 원본 학습 데이터 시간 범위는 **05~24시**이며, 웹 서비스 입력은 **06~23시**로 제한한다.

| 데이터 | 결합 기준 | 주요 원본 컬럼 |
|:---|:---|:---|
| 지하철 승하차 | 역·날짜·시간 | `passenger_count` |
| 공휴일 | 날짜 | `is_holiday` |
| 기상 | 날짜 | 기온, 강수량, 풍속, 습도, 적설량 |
| 상권 매출 | 역·연도·분기 | 요일별·시간대별·평일·주말 매출 |
| 생활인구 | 역·연도·분기 | 성별·연령별·요일별·시간대별 인구 |
| 행사 | 역·행사 시작일 | 행사 수, 행사 여부 |
| 학교 | 역 | 초·중·고·대학교 수 |

`training_data.py`는 결측 외부 데이터를 SQL `COALESCE(..., 0)`으로 처리하며, 대상 10개 역만 필터링한다.

---

# 📊 Exploratory Data Analysis

최종 노트북에서는 데이터 조회 후 역별 표본 수, 날짜 범위, 시간 범위 및 기본 분포를 확인한다.

## 데이터 검증 결과

| 항목 | 결과 |
|:---|:---|
| 기간 | 2022-01-01 ~ 2025-12-31 |
| 행·열 | 290,522행 × 62열 |
| 대상 역 | 10개 |
| 원본 시간 | 05~24시 |
| 타깃 | `passenger_count` |

## 시각화

---

<img src="img/eda_T.png" width="850">
<img src="img/eda_W.png" width="850">
<img src="img/eda_S_T.png" width="850">
<img src="img/eda_correlation_heatmap.png" width="850">

---

---

# 🔗 데이터 파이프라인

```text
CSV·공공데이터
  ↓
역명·상권명·행정구 매핑
  ↓
insert_*.py
  ↓
MySQL 테이블 적재
  ↓
training_data.py SQL JOIN
  ↓
290,522행 × 62열 DataFrame
  ↓
preprocess.py와 학습 노트북
  ↓
47개 최종 Feature
  ↓
log1p 타깃 학습
  ↓
LightGBM 예측
  ↓
expm1 역변환
```

---

# 🔧 Feature Engineering

## 1. 원본 데이터 축약

요일별·시간대별로 각각 여러 컬럼을 모두 모델에 넣지 않고, 예측 날짜와 시간에 맞는 값을 선택해 단일 피처로 축약한다.

```text
mon_sales ~ sun_sales
        ↓ day_of_week 선택
day_sales

sales_00_06 ~ sales_21_24
        ↓ hour 구간 선택
hour_sales
```

생활인구 역시 같은 방식으로 `day_population`, `hour_population`을 생성한다.

## 2. 시간 파생변수

- 오전 출근 시간: `is_morning_rush`
- 오후 퇴근 시간: `is_evening_rush`
- 통합 출퇴근 시간: `is_rush_hour`
- 주간·야간 구분: `is_daytime`, `is_night`
- 시간 순환 인코딩: `hour_sin`, `hour_cos`
- 월 순환 인코딩: `month_sin`, `month_cos`

## 3. 기상 파생변수

- `is_rain`
- `is_snow`
- `is_bad_weather`

## 4. 과거 이용 통계 피처

학습 데이터에서만 통계표를 생성해 미래 데이터 누수를 방지하고, 서비스 시에는 pkl artifact에 저장된 통계표를 병합한다.

| 통계표 | 병합 키 | 생성 피처 |
|:---|:---|:---|
| `station_hour` | 역·시간 | 평균, 표준편차, 중앙값 |
| `station_weekday_hour` | 역·요일·시간 | 평균 |
| `station_month_hour` | 역·월·시간 | 평균 |
| `station_holiday_hour` | 역·공휴일·시간 | 평균 |

통계표에서 찾을 수 없는 조합은 artifact의 `history_fallback_value=4552.0`을 사용한다.

## 5. 최종 모델 Feature — 47개

| 피처 | 설명 |
|:---|:---|
| `station_id` | 역 식별자 |
| `hour` | 시간 |
| `quarter` | 분기 |
| `month` | 월 |
| `day_of_week` | 요일(MySQL DAYOFWEEK) |
| `week_of_year` | 연중 주차 |
| `is_weekend` | 주말 여부 |
| `is_holiday` | 공휴일 여부 |
| `is_morning_rush` | 오전 출근 시간 여부 |
| `is_evening_rush` | 오후 퇴근 시간 여부 |
| `is_rush_hour` | 출퇴근 시간 여부 |
| `is_daytime` | 주간 여부 |
| `is_night` | 야간 여부 |
| `hour_sin, hour_cos` | 시간 순환 인코딩 |
| `month_sin, month_cos` | 월 순환 인코딩 |
| `station_hour_mean/std/median` | 역×시간 과거 승객 통계 |
| `station_weekday_hour_mean` | 역×요일×시간 과거 평균 |
| `station_month_hour_mean` | 역×월×시간 과거 평균 |
| `station_holiday_hour_mean` | 역×공휴일×시간 과거 평균 |
| `temp, rainfall, wind_speed, humid, snowfall` | 기상 정보 |
| `is_rain, is_snow, is_bad_weather` | 기상 파생변수 |
| `day_sales, hour_sales` | 선택 요일·시간대 매출 |
| `weekday_sales, weekend_sales` | 평일·주말 매출 |
| `total_population, male_population, female_population` | 생활인구 |
| `day_population, hour_population` | 선택 요일·시간대 생활인구 |
| `event_count, is_event_day` | 행사 정보 |
| `elementary_count, middle_count, high_count, university_count, total_school_count` | 학교 정보 |

> `station_name`, `use_date`, `year`, 원본 요일별 매출·인구 컬럼 및 타깃 `passenger_count`는 최종 모델 입력 47개에 포함되지 않는다.

---

# 🧪 데이터 분할 전략

```text
2022-01-01 ───────────── 2024-12-31 │ 2025-01-01 ───────────── 2025-12-31
            개발 데이터             │              Hold-out
```

- 개발 데이터: 2022~2024년
- 최종 Hold-out: 2025년
- 모델 평가용 `TimeSeriesSplit`: 3개 Fold
- 과거 통계 OOF 생성용 분할: 5개 Fold
- 타깃 변환: `log1p`
- 예측 역변환: `expm1`
- Random Seed: 42

---
    
# 💡 가설 수립 및 CSV 검증 결과

모델 학습 전 승객 수에 영향을 줄 것으로 예상되는 요인을 H1~H5로 정의하고,
`experiment_results`의 모델 비교 CSV를 기준으로 각 가설을 검증하였다.

## 가설 검증 요약

| 가설 | 핵심 내용 | 최우수 모델 | RMSLE | R² |
|:---:|:---|:---|---:|---:|
| H1 | 출퇴근 시간대 영향 | LinearRegression_DateTime | 1.043137 | 0.162176 |
| H2 | 평일·주말 패턴 차이 | LinearRegression_DateTime | 1.052154 | 0.162463 |
| H3 | 역별 이용 패턴 차이 | LinearRegression_DateTime | 1.047869 | 0.173522 |
| H4 | 공휴일 패턴 차이 | MeanBaseline | 1.076252 | -0.007998 |
| H5 | 행사 및 비선형 패턴 | RandomForest | **0.193873** | **0.961083** |

> 각 가설 실험은 서로 다른 피처 구성과 모델을 사용했기 때문에,
> H1~H5의 수치를 최종 LightGBM 성능과 직접 비교하기보다
> 가설별 실험 결과로 해석하였다.

---

## H1 — 출퇴근 시간대 영향

**가설**  
출퇴근 시간대에는 승객 수가 증가할 것이다.

**검증 피처**  
`hour`, 출퇴근 시간 구간, 시간대 관련 변수

**결과**

- RMSLE: **1.043137**
- RMSE: **3,739.825**
- MAE: **2,704.992**
- R²: **0.162176**
- Mean Baseline 대비 RMSLE 약 **3.08% 개선**

시간대 변수만으로도 평균값 예측보다 나은 결과를 얻었지만,
전체 승객 수 변동을 충분히 설명하기에는 한계가 있었다.
최종 모델에서는 출퇴근 여부와 역×시간 과거 통계를 함께 반영하였다.

---

## H2 — 평일·주말 패턴 차이

**가설**  
평일과 주말의 지하철 이용 패턴은 다를 것이다.

**검증 피처**  
`day_of_week`, `is_weekend`, 요일 관련 변수

**결과**

- RMSLE: **1.052154**
- RMSE: **3,739.184**
- MAE: **2,705.633**
- R²: **0.162463**
- Mean Baseline 대비 RMSLE 약 **2.24% 개선**

요일과 주말 여부는 의미 있는 변수였지만,
단독 사용보다는 역·시간·공휴일 관련 변수와 결합할 필요가 있었다.

---

## H3 — 역별 이용 패턴 차이

**가설**  
역마다 기본 이용량과 시간대별 이용 패턴이 다를 것이다.

**검증 피처**  
`station_id`, 역별·역×시간 패턴 변수

**결과**

- RMSLE: **1.047869**
- RMSE: **3,714.414**
- MAE: **2,714.372**
- R²: **0.173522**
- Mean Baseline 대비 RMSLE 약 **2.64% 개선**

H1~H3 선형 실험 중 RMSE와 R²가 가장 우수했다.
이를 바탕으로 최종 모델에 `station_hour_mean`,
`station_weekday_hour_mean` 등의 과거 통계 피처를 반영하였다.

---

## H4 — 공휴일 패턴 차이

**가설**  
공휴일에는 일반 평일과 다른 이용 패턴이 나타날 것이다.

**검증 피처**  
`is_holiday`, 공휴일 여부

**결과**

- Mean Baseline RMSLE: **1.076252**
- 공휴일 피처 적용 모델 RMSLE: **1.298339**
- RMSE: **2,526.685**
- MAE: **1,788.985**
- R²: **0.617569**

RMSE와 R²는 크게 개선되었지만 RMSLE는 악화되었다.
작은 승객 수 구간에서 상대 오차가 커진 것으로 해석되며,
최종 모델에서는 공휴일 여부를 단독으로 사용하지 않고
역×공휴일×시간 통계와 함께 반영하였다.

---

## H5 — 행사 및 비선형 패턴

**가설**  
행사 개최 시 인근 역 이용객이 증가할 것이다.

**검증 피처**  
`event_count`, `is_event_day`, 과거 패턴 및 비선형 모델

**결과**

- 최우수 모델: **RandomForest**
- RMSLE: **0.193873**
- RMSE: **806.020**
- MAE: **498.726**
- R²: **0.961083**
- Pattern Baseline 대비 RMSLE 약 **39.37% 개선**
- Mean Baseline 대비 RMSLE 약 **81.99% 개선**

행사 정보와 과거 패턴을 비선형 트리 모델에 결합했을 때
성능이 크게 향상되었다.
이 결과를 바탕으로 최종 단계에서 RandomForest,
XGBoost, LightGBM 및 앙상블 모델을 비교하였다.

---

## 종합 결론

- 시간, 요일, 역, 공휴일, 행사 변수는 각각 일정한 설명력을 보였다.
- 단일 선형 모델만으로는 복잡한 승객 수 패턴을 충분히 설명하기 어려웠다.
- 역별 과거 통계와 행사 정보를 비선형 모델에 결합했을 때 성능이 크게 향상되었다.
- 최종적으로 2024 Validation RMSLE가 가장 낮은 **LightGBM 0.170042**를 서비스 모델로 선정하였다.

---

# 🤖 머신러닝 모델 개발

## 1. 문제 정의

본 프로젝트는 역·날짜·시간과 외부 환경 데이터를 입력받아 해당 시간대의 승객 수를 예측하는 회귀 문제로 정의하였다.

- 타깃: `passenger_count`
- 타깃 변환: `log1p`
- 예측 역변환: `expm1`
- 평가 지표: RMSLE, RMSE, MAE, R²
- Random Seed: 42

---

## 2. 개발 데이터와 최종 평가 데이터

```text
2022~2023년
모델 학습
      ↓
2024년
Validation 및 모델 선택
      ↓
2022~2024년 전체 재학습
      ↓
2025년
최종 Hold-out 평가
```

2025년 데이터는 모델 선택과 Optuna 튜닝에 사용하지 않고 최종 평가 단계에서 한 번만 사용하였다.

---

## 3. 모델 개발 과정

```text
LinearRegression Baseline
        ↓
RandomForest · LightGBM · XGBoost
        ↓
Optuna 하이퍼파라미터 탐색
        ↓
Historical Mean Baseline 비교
        ↓
Voting Regressor 비교
        ↓
OOF Stacking 비교
        ↓
Validation RMSLE 기준 최종 구조 선택
        ↓
LightGBM 선정
        ↓
2022~2024년 전체 재학습
        ↓
2025 Hold-out 검증
        ↓
Joblib Artifact 저장 및 재로딩 검증
```

---

# ⚙️ Optuna 하이퍼파라미터 튜닝

## 공통 설정

| 설정 | 값 |
|:---|:---|
| Sampler | TPE Sampler |
| 방향 | RMSLE 최소화 |
| 모델별 Trial 수 | 10 |
| 모델별 최대 시간 | 1,800초 |
| 평가 방식 | 날짜 단위 `TimeSeriesSplit` |
| CV Fold | 3 |
| Random Seed | 42 |

## RandomForest 탐색 범위

| 파라미터 | 범위 |
|:---|:---|
| `n_estimators` | 100~400, 50 단위 |
| `max_depth` | 5~20, 5 단위 |
| `min_samples_split` | 2~10 |
| `min_samples_leaf` | 1~5 |
| `max_features` | `sqrt`, `log2`, `0.7` |

### RandomForest 최적 결과

| 항목 | 결과 |
|:---|:---|
| Best CV RMSLE | **0.174965** |
| `n_estimators` | 150 |
| `max_depth` | 20 |
| `min_samples_split` | 8 |
| `min_samples_leaf` | 5 |
| `max_features` | 0.7 |

---

## LightGBM 탐색 범위

| 파라미터 | 범위 |
|:---|:---|
| `n_estimators` | 300~1,000, 100 단위 |
| `learning_rate` | 0.01~0.08, Log Scale |
| `num_leaves` | 20~128 |
| `max_depth` | 5~14 |
| `min_child_samples` | 10~70 |
| `subsample` | 0.6~1.0 |
| `colsample_bytree` | 0.6~1.0 |
| `reg_alpha` | 0.0001~2.0, Log Scale |
| `reg_lambda` | 0.0001~2.0, Log Scale |

### LightGBM 최적 결과

| 항목 | 결과 |
|:---|:---|
| Best CV RMSLE | **0.181654** |
| `n_estimators` | 500 |
| `learning_rate` | 0.012252 |
| `num_leaves` | 94 |
| `max_depth` | 9 |
| `min_child_samples` | 17 |
| `subsample` | 0.798071 |
| `colsample_bytree` | 0.613755 |
| `reg_alpha` | 0.814731 |
| `reg_lambda` | 0.001297 |

---

## XGBoost 탐색 범위

| 파라미터 | 범위 |
|:---|:---|
| `n_estimators` | 300~1,000, 100 단위 |
| `learning_rate` | 0.01~0.08, Log Scale |
| `max_depth` | 4~12 |
| `min_child_weight` | 1~10 |
| `subsample` | 0.6~1.0 |
| `colsample_bytree` | 0.6~1.0 |
| `reg_alpha` | 0.0001~2.0, Log Scale |
| `reg_lambda` | 0.0001~2.0, Log Scale |

> XGBoost의 정확한 Best Parameter와 Best CV RMSLE는 노트북 실행 결과에 기록되어 있으나, 현재 추출된 로그 일부만으로는 전체 값을 확정하지 않았다.

---

# 📊 Optuna 적용 전·후 비교

최종 노트북에는 튜닝 후 모델 성능은 저장되어 있지만, 동일 Feature와 동일 Validation 구간에서 계산한 각 트리 모델의 명확한 **튜닝 전 성능 표**는 별도로 출력되어 있지 않다.

따라서 README에 임의의 Before 값을 작성하지 않고, 추후 노트북에서 기본 파라미터 모델을 다시 실행해 아래 표를 채우는 방식으로 구성한다.

| 모델 | 튜닝 전 RMSLE | Optuna Best CV RMSLE | 2024 Validation RMSLE |
|:---|---:|---:|---:|
| RandomForest | 추후 측정 | 0.174965 | 0.175047 |
| LightGBM | 추후 측정 | 0.181654 | **0.170042** |
| XGBoost | 추후 측정 | 노트북 결과 확인 필요 | 0.181533 |

```
<!-- 추후 생성할 이미지 -->
<img src="img/optuna_before_after.png" width="850">
<img src="img/optuna_history.png" width="850">
<img src="img/optuna_parameter_importance.png" width="850">
```

---

# 📈 2024 Validation 모델 비교

| 모델 | RMSLE | RMSE | MAE | R² |
|:---|---:|---:|---:|---:|
| **LightGBM** | **0.170042** | 663.069942 | 383.702714 | 0.973663 |
| Voting | 0.173188 | 648.648087 | 369.643461 | 0.974796 |
| OOF Stacking | 0.173439 | 645.520778 | 362.747834 | 0.975038 |
| RandomForest | 0.175047 | 644.455506 | 359.864923 | 0.975121 |
| XGBoost | 0.181533 | 699.274289 | 410.108612 | 0.970708 |
| Historical Mean Baseline | 0.319782 | 1,345.659549 | 748.861679 | 0.891527 |
| LinearRegression | 0.496357 | 2,531.855702 | 1,463.080944 | 0.616003 |

RMSLE를 주요 선정 지표로 사용했기 때문에 가장 낮은 RMSLE를 기록한 LightGBM을 최종 구조로 선택하였다.

---

# 🧩 앙상블 비교

## Voting

RandomForest, LightGBM, XGBoost의 예측값을 단순 평균하여 최종 예측값을 생성하였다.

```text
RandomForest Prediction
LightGBM Prediction
XGBoost Prediction
          ↓
       평균
          ↓
Voting Prediction
```

## OOF Stacking

날짜 단위 `TimeSeriesSplit`으로 생성한 OOF 예측값을 메타 피처로 사용하고, Ridge 회귀를 메타 모델로 적용하였다.

```text
RF · LGBM · XGB
      ↓
날짜 단위 OOF 예측
      ↓
log1p 메타 피처
      ↓
Ridge Meta Model
      ↓
Stacking Prediction
```

Voting과 Stacking은 RMSE·MAE·R²에서 일부 장점을 보였지만 RMSLE 기준으로는 LightGBM 단일 모델보다 낮은 성능을 기록하지 못했다.

---

# 🏆 최종 모델 선정 이유

LightGBM을 실제 FastAPI 서비스 모델로 선정한 이유는 다음과 같다.

- 후보 모델 중 가장 낮은 2024 Validation RMSLE
- 앙상블보다 단순한 추론 구조
- 서비스 응답에 적합한 빠른 추론
- 비선형 관계와 다수의 수치 피처 처리
- Feature Importance 제공
- 2025 Hold-out에서도 안정적인 일반화 성능 확인

---

# 🌳 LightGBM Feature Importance

## 상위 20개 피처

| 순위 | Feature | Importance |
|---:|:---|---:|
| 1 | `station_weekday_hour_mean` | 4,138 |
| 2 | `station_holiday_hour_mean` | 3,093 |
| 3 | `week_of_year` | 2,996 |
| 4 | `day_of_week` | 2,454 |
| 5 | `temp` | 2,437 |
| 6 | `hour` | 1,946 |
| 7 | `humid` | 1,864 |
| 8 | `day_sales` | 1,831 |
| 9 | `station_hour_std` | 1,549 |
| 10 | `rainfall` | 1,508 |
| 11 | `total_population` | 1,464 |
| 12 | `day_population` | 1,460 |
| 13 | `wind_speed` | 1,446 |
| 14 | `is_holiday` | 1,383 |
| 15 | `weekday_sales` | 1,348 |
| 16 | `station_hour_median` | 1,273 |
| 17 | `station_id` | 1,110 |
| 18 | `weekend_sales` | 1,024 |
| 19 | `month` | 939 |
| 20 | `month_sin` | 933 |

과거 역별·요일별·시간대별 통계가 가장 높은 중요도를 기록했으며, 날씨·매출·생활인구 피처도 주요 변수로 사용되었다.

<img src="img/Feature_importance.png" width="850">

---

---

# 📉 2025 Hold-out 최종 평가

2024년 Validation에서 선정한 LightGBM을 2022~2024년 전체 데이터로 재학습한 뒤, 모델 선택에 사용하지 않은 2025년 데이터를 평가하였다.

| 지표 | 결과 |
|:---|---:|
| RMSLE | **0.165954** |
| RMSE | **712.129056** |
| MAE | **413.757989** |
| R² | **0.970381** |

## 역별 Hold-out 결과

| 역 | RMSLE | RMSE | MAE | R² |
|:---|---:|---:|---:|---:|
| 신도림역 | 0.118434 | 466.108570 | 317.620329 | 0.970029 |
| 홍대입구역 | 0.122232 | 831.171933 | 551.412139 | 0.961471 |
| 을지로입구역 | 0.124107 | 522.616240 | 299.778922 | 0.980508 |
| 삼성역 | 0.146590 | 689.524357 | 399.264526 | 0.971114 |
| 구로디지털단지역 | 0.162611 | 439.002331 | 234.471612 | 0.988118 |
| 선릉역 | 0.181729 | 498.743196 | 279.309557 | 0.984824 |
| 신림역 | 0.187888 | 403.791294 | 271.891198 | 0.980804 |
| 강남역 | 0.190056 | 732.691839 | 466.201545 | 0.979296 |
| 잠실역 | 0.194534 | 1,006.659353 | 593.836096 | 0.949981 |
| 성수역 | 0.202209 | 1,123.894647 | 724.985244 | 0.903705 |


<img src="img/시간대별.png" width="850">
<img src="img/역별.png" width="850">
<img src="img/T-F.png" width="850">


---

# 🧪 MLflow 실험 관리

## Tracking 설정

- Tracking URI: 팀 MLflow Server
- Experiment: `seoul_subway`
- 개발 Run: `final_{model_name}`
- 최종 Hold-out Run: `final_final_LightGBM`
- Artifact Run: `final_artifact_LightGBM`

## 기록 항목

### Parameters

- 타깃 및 변환 방식
- Feature 개수
- Optuna Trial 수
- CV Fold 수
- 과거 통계 OOF Fold 수
- 모델별 Best Parameter

### Metrics

- Validation RMSLE
- Validation RMSE
- Validation MAE
- Validation R²
- CV RMSLE 및 표준편차
- Hold-out RMSLE
- Hold-out RMSE
- Hold-out MAE
- Hold-out R²

### Artifacts

- 최종 Joblib 모델
- 2025 Hold-out 예측 CSV


<img src="img/2025_Hold-out.png" width="850">
<img src="img/mlflow_model_comparison.png" width="850">


---

# 💾 최종 모델 Artifact

최종 저장 파일에는 모델 객체뿐 아니라 서비스 추론에 필요한 전처리 정보도 함께 저장한다.

```text
model
model_name
feature_columns
target_column
target_stations
history_tables
history_fallback_value
best_rf_params
best_lgbm_params
best_xgb_params
development_scores
holdout_metrics
train_period
holdout_period
target_transform
prediction_inverse_transform
random_seed
optuna_trials
created_at
```

- 모델 파일: `models_pkl/subway_final_model.pkl`
- Hold-out 결과: `models_pkl/subway_2025_holdout_predictions.csv`
- 서비스 로딩 우선순위: `subway_final_model_v10.pkl` → `subway_final_model.pkl`

저장 직후 모델을 다시 불러와 Hold-out 예측값을 비교했으며, 저장 전후 최대 차이는 **0.0**으로 확인되었다.

---

# 🗄 Database

## 데이터베이스 설계

서비스는 SQLAlchemy ORM 기반으로 MySQL을 사용하며 사용자 기능과 머신러닝 서비스를 모두 DB 중심으로 구성하였다.

---
## ERD


<img src="img/subway_erd.png" width="1100">

---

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

---

# 🌐 FastAPI & Swagger

FastAPI의 자동 문서 기능을 이용하여 API를 관리하였다.

## User

- 회원가입
- 로그인
- 내 정보
- 최근 로그인

## Prediction

- 승객 수 예측
- 예측 기록 조회
- 예측 기록 삭제

## Favorite

- 관심 역 등록
- 관심 역 삭제
- 관심 역 조회

## Suggestion

- 건의사항 등록
- 내 건의사항 조회

## Admin

- 회원 관리
- 행사 관리
- 건의사항 상태 변경
- 통계 조회

---

<img src="img/subway.jpg" width="400">
<img src="img/user.jpg" width="350">
<img src="img/admin1.jpg" width="400">
<img src="img/admin2.jpg" width="400">
<img src="img/predict2.jpg" width="400">
<img src="img/suggestions.jpg" width="400">
<img src="img/favorites.jpg" width="400">   
<img src="img/default.jpg" width="400">

---

---

# 🖥 서비스 화면

## 메인

> <img src="img/main.jpg" width="700">

## 예측

> <img src="img/predict.jpg" width="700">

## 예측결과 

> <img src="img/predict_play.jpg" width="700">

## 마이페이지

> <img src="img/mypage.png" width="700">

## 관리자

> <img src="img/admin.jpg" width="700">

---

# 🔧 Trouble Shooting

| 문제 | 원인 | 해결 | 결과 |
|:---|:---|:---|:---|
| 데이터 누수 | 미래 통계 사용 | 과거 통계 OOF 생성 | 일반화 향상 |
| 역명 불일치 | 데이터셋 표기 차이 | 역명 정규화 | Join 성공 |
| LocalStorage 저장 | 사용자 분리 불가 | PredictionHistory DB 저장 | 계정별 기록 |
| Favorites 로컬 저장 | 새 계정에도 동일 데이터 | DB 저장 | 사용자별 관리 |
| Suggestion 상태 관리 | 상태 저장 없음 | ENUM 컬럼 및 관리자 수정 API | 처리 상태 표시 |
| suggestion_time 컬럼 오류 | ORM-DB 불일치 | 테이블 재생성 | 정상 조회 |
| last_login_at 미기록 | 로그인 갱신 없음 | 로그인 시 DB 업데이트 | 최근 로그인 확인 |
| Railway DB 연결 실패 | 환경변수 누락 | Railway Variables 수정 | 정상 배포 |

---

## 잘한 점

- 다양한 회귀 모델 비교
- Optuna를 이용한 자동 최적화
- MLflow 기반 실험 관리
- FastAPI와 머신러닝 통합
- 관리자 페이지 구현

## 아쉬운 점

- 모바일 UI 개선 필요
- 실시간 데이터 미적용
- SHAP 분석 미적용

---

# 🚀 향후 개선

- 실시간 API 기반 자동 데이터 수집
- SHAP 기반 예측 설명
- Docker 컨테이너화
- GitHub Actions 기반 CI/CD
- Redis Cache
- 자동 재학습 파이프라인
- 모델 Registry 활용

---

# 🏅 Performance Summary

| 항목 | 결과 |
|------|------:|
| 학습 데이터 | 290,522행 |
| 최종 Feature | 47개 |
| 대상 역 | 10개 |
| 비교 모델 | 7개 |
| Validation RMSLE | 0.170042 |
| Hold-out RMSLE | 0.165954 |
| 최종 모델 | LightGBM v10 |
| 서비스 | FastAPI + Railway |

---

# 🙏 Thanks

본 프로젝트는 공공데이터 기반 머신러닝 서비스 개발 전 과정을 경험하기 위해 수행하였다.

데이터 수집부터 Feature Engineering, 모델 개발, 하이퍼파라미터 튜닝, MLflow 실험 관리, FastAPI 서비스 구현, Railway 배포까지 전체 파이프라인을 직접 구축하였다.


