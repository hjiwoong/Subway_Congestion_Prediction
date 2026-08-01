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

> <img src="img/Seee.png" width="850">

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

> <img src="img/Validation.png" width="700">

> <img src="img/2025_Hold-out.png" width="700">

---

# 📋 최종 모델 성능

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

> <img src="img/2025_Hold-out.png" width="700">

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

# 📡 Swagger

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
      <td align="center"><img src="img/subway.jpg" width="400"></td>
      <td>
        <b>지하철 기본정보</b>
        <ul>
          <li>전체 지하철역 목록 조회 및 역별 시간대별 혼잡도 데이터 제공</li>
          <li>지하철역 혼잡도 예측 요청 처리</li>
        </ul>
      </td>
    </tr>
    <tr>
      <td align="center"><img src="img/user.jpg" width="350"></td>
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
      <td align="center"><img src="img/admin1.jpg" width="400"></td>
      <td>
        <b>관리자 정보 (통계 및 모니터링)</b>
        <ul>
          <li>시스템 요약, 모델 성능 지표(MAE/RMSE), 시간대별/일별/월별 혼잡도 통계 조회</li>
          <li>홀드아웃 검증 산점도 및 역사 이슈 현황 모니터링</li>
        </ul>
      </td>
    </tr>
    <tr>
      <td align="center"><img src="img/admin2.jpg" width="400"></td>
      <td>
        <b>관리자 데이터 관리</b>
        <ul>
          <li>사용자 권한/상태 변경 및 계정 삭제</li>
          <li>공지사항/이벤트 등록 및 삭제, 사용자 건의사항 처리 상태 변경</li>
        </ul>
      </td>
    </tr>
    <tr>
      <td align="center"><img src="img/predict2.jpg" width="400"></td>
      <td>
        <b>혼잡도 예측</b>
        <ul>
          <li>예측 대상 지하철역 목록 조회</li>
          <li>날짜 및 시간 조건 기반의 미래 혼잡도 예측 API</li>
        </ul>
      </td>
    </tr>
    <tr>
      <td align="center"><img src="img/suggestions.jpg" width="400"></td>
      <td>
        <b>건의사항</b>
        <ul>
          <li>사용자 건의사항 작성 및 제출</li>
          <li>내가 작성한 건의사항 목록 조회</li>
        </ul>
      </td>
    </tr>
    <tr>
      <td align="center"><img src="img/favorites.jpg" width="400"></td>
      <td>
        <b>관심역</b>
        <ul>
          <li>즐겨찾기(관심 역) 목록 조회, 추가 및 삭제 기능</li>
        </ul>
      </td>
    </tr>
    <tr>
      <td align="center"><img src="img/default.jpg" width="400"></td>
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

# 🧩 트러블슈팅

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

# 👥 팀 회고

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

# 🚀 향후 개선

- 실시간 데이터 수집
- 자동 재학습
- Docker
- GitHub Actions(CI/CD)
- Redis Cache
- SHAP 분석 고도화
- Transformer 기반 모델 비교

---

# 📅 프로젝트 Timeline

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



