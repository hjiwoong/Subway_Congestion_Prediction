# 서울 지하철 승객 수 예측 시스템 (Subway Passenger Prediction System)

> **공공데이터와 머신러닝을 활용한 서울 지하철 시간대별 승객 수 예측 웹 서비스**
> **Railway 배포**
> - 서비스 : https://subproject-production.up.railway.app
  - Swagger : https://subproject-production.up.railway.app/docs

---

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
- 공공데이터 활용
- 머신러닝 모델 성능 비교
- Optuna 기반 하이퍼파라미터 튜닝
- OOF Stacking 앙상블 구현
- FastAPI 기반 예측 API 개발
- 사용자 중심 웹 서비스 구현

---

# 시스템 아키텍처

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
             (Optuna + Stacking)
                       │
                       ▼
             subway_final_model.pkl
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

# 프로젝트 구조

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

# 데이터 구성

| 데이터 | 내용 |
|---------|------|
| 지하철 승하차 | 서울 열린데이터광장 |
| 공휴일 | 공공데이터포털 |
| 행사 | 서울시 행사 데이터 |
| 유동인구 | 서울 생활인구 |
| 상권 | 서울시 상권 데이터 |
| 학교 | 서울 열린데이터 |

---

# 데이터 파이프라인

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

# 머신러닝 파이프라인

## Feature Engineering

- 역 정보
- 날짜
- 시간
- 월
- 요일
- 공휴일 여부
- 행사 여부
- 유동인구
- 상권
- 학교
- 역 평균 승객 수
- 시간대 평균 승객 수
- Sin / Cos 시간 주기성

---

## 사용 모델

- Linear Regression
- Ridge
- Random Forest
- Gradient Boosting
- XGBoost
- LightGBM
- Voting Regressor
- OOF Stacking

---

## Hyper Parameter Tuning

Optuna를 이용하여

- RandomForest
- XGBoost
- LightGBM

의 하이퍼파라미터를 자동 탐색하였습니다.

---

## 평가 지표

- RMSLE
- RMSE
- MAE
- R² Score

---

# 기술 스택

## Backend

- FastAPI
- SQLAlchemy
- Pydantic
- JWT

## Database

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

# 주요 기능

### 사용자

- 회원가입
- 로그인
- JWT 인증
- 승객 수 예측
- 관심역 등록
- 최근 예측 기록 조회
- 마이페이지

### 관리자

- 회원 관리
- 건의사항 관리
- 행사 데이터 관리

---

# 모델 성능

<img src="img/Validation.png" width="700">

<img src="img/2025_Hold-out.png" width="700">

---

---
# Database

# 🗄️ Database ERD

서울시 지하철 혼잡도 예측 시스템에서 사용하는 데이터베이스 구조입니다.

사용자 정보, 즐겨찾기, 예측 기록을 관리하며 지하철역을 중심으로
생활인구, 상권, 학교, 행사, 시간대별 이용량, 기상 데이터를 통합하여
혼잡도 예측 모델의 학습 및 서비스에 활용합니다.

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

# 기타

| 테이블 | 설명 | 주요 컬럼 |
|:---|:---|:---|
| `user_event` | 사용자 문의 | id, member_name, station, content, status, created_at |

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

# ERD

<p align="center">
    <img src="img/subway_erd.png" width="5000">
</p>

<p align="center">
    <b>서울시 지하철 혼잡도 예측 시스템 데이터베이스 구조</b>
</p>

---

## 주요 엔드포인트

**회원 / 인증**

| 메서드 | 경로 | 설명 |
| --- | --- | --- |
| POST | `/users/signup` | 회원가입         |
| POST | `/users/login`  | 로그인 (JWT 발급) |
| GET | `/prediction-history/me` | 내 예측 이력 조회 |
| DELETE | `/prediction-history/{history_id}` | 특정 예측 이력 |
| DELETE | `/prediction-history/me/all` | 전체 예측 이력 |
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

<img src="img/main.jpg" width="700">

---

### 예측 화면

<img src="img/predict.jpg" width="700">

---

### 예측 결과

<img src="img/predict_play.jpg" width="700">

---

### 관리자 페이지

<img src="img/admin.jpg" width="700">

---

# :mag:팀 전체 회고록

**잘한 점(공통)**
- 각자 맡은 역할에 대한 임무를 성실히 수행함
- 다양한 머신러닝 알고리즘의 고루 분배와 체계적인 실험 진행을 진행함
- 적극적인 Optuna 활용을 통해 수동적인 튜닝에 의존하지 않고 자동화된 최적화 기법을 구현해 모델 성능 최적화 및 극대화 기반을 기여함
- HTML 디자인이 실제로 서비스(Google, Naver 등...)하는 것과 유사하고 깔끔하면서 현대적이게 구현하였음

**잘한 점(ML)**
- 과거 패턴 통계표를 통해서 데이터 누수가 발생하지 않도록 설계함
- 충실한 EDA - 각각의 데이터(시간대, 요일, 역별 패턴 시각화, 중복된 데이터 검증 및 병합, 결측 요약까지 완벽하다고 생각함)
- 준수한 최적화 - 지속적인 튜닝을 통해 오차율을 최대한 낮춤

**잘한 점(프론트 및 백엔드)**
- 컨셉에 맞는 UI - 2호선 데이터만을 사용하는 것을 고려해 2호선 색상(#00B140)을 사용하였음
- 관리자 메뉴가 실제 서비스와 유사한 수준으로 설계함(서비스 현황에 대한 자세한 내용, 회원 관리, 이벤트 및 회원 관리 등 기능이 잘 구현됨)
- 데스크톱 및 모바일 반응형 대응이 잘 갖춰짐

**아쉬운 점**
- ChatGPT, Gemini, Claude 등 AI에 대한 의존도가 높았던 것
- HTML : 관리자 대시보드를 모바일 비율로 볼 경우 [사용자 화면], [로그아웃] 버튼이 상단 헤더(nav-container) 영역을 벗어남

**다음 프로젝트에 적용할 것**
- 비밀번호 변경 서비스
- 사용자가 직접 건의사항 수정 및 제거하는 기능
- 통계 대시보드 카드 클릭 시 바로가기 기능

**팀원별 실험 기록**
| 팀원(가나다순) | 실험 내용 | 주요 발견 |
|----------------|----------|----------|
| 서동명 | 팀원이 각자 실험한 LR, RF, XG, LGBM에 대한 비교 및 추가적인 파라미터 튜닝과 보정 | 개별 모델 튜닝 결과를 통합·비교하여 최종 앙상블이나 상위 성능 모델 선정에 기여한 인사이트(예: 특정 모델의 잔차 분석 결과 및 보정 효과) 기록
| 김민지 | LinearRegression + 파라미터 튜닝 | 선형 모델 특성상 하이퍼파라미터 튜닝(규제 등)에 따른 성능 변화 폭이 크지 않음을 확인, 혹은 다중공선성이나 스케일링 전처리가 모델 성능에 미치는 영향 기록
| 김지수 | RandomForest + 파라미터 튜닝 | n_estimators, max_depth 등 주요 파라미터 조율에 따른 과적합(Overfitting) 방지 효과 및 OOB(Out-of-Bag) 점수 변화 추이 기록
| 김태환 | XGBoost + 파라미터 튜닝 | 학습률(learning_rate)과 트리 깊이(max_depth) 조정을 통한 학습 속도 및 평가지표(RMSE, MAE 등)의 개선 여부 기록
| 전지웅 | LightGBM + 파라미터 튜닝 | 리프 노드 수(num_leaves) 및 min_child_samples 조율에 따른 학습 속도 향상 및 성능 최적화 결과 기록
| 홍성민 | 각각 Optuna 구현 | Optuna를 활용한 자동 최적화 결과, 수동 튜닝 대비 탐색 시간 효율성 및 각 모델별 최적의 하이퍼파라미터 조합(Best Parameters) 도출 기록

**사용한 앙상블 방식과 결과**
| 앙상블 방식 | 구성 모델 | RMSLE |
|----------------|----------|----------|
| Boosting | LightGBM(약한 학습기 - Weak Learner, 결정 트리 - Decision Tree)| 0.170042 |
| Bagging, 부트스트랩 aggregating | RandomForest, 결정 트리(Decision Tree) | 0.175047 |
| Boosting, Extreme Gradient Boosting | XGBoost(약한 학습기 - Weak Learner, 결정 트리 - Decision Tree) | 0.181533 |
| 단일 모델(미적용) | LinearRegression, 선형 회귀 단일 모델 | 0.496357 |

---

---

# 향후 개선 사항

- 실시간 운행 정보 반영
- Docker 기반 배포
- CI/CD 구축
- Transformer 기반 시계열 모델 비교
- 예측 결과 시각화 기능 강화

---

---

# Railway 배포


---

---

# Swagger
<table>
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