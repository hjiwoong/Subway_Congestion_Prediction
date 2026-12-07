# 🚇 서울 지하철 2호선 승객 수·혼잡도 예측 서비스

공공데이터 7종(승하차, 공휴일, 날씨, 상권 매출, 생활인구, 행사, 학교)을 결합해 2호선 주요 10개 역의 시간대별 승객 수를 예측하고, 사용자용·관리자용 웹으로 제공하는 FastAPI 서비스입니다.

- 기간: 2026.07.13 ~ 2026.08.03 (5명)
- 배포: Railway에 배포해 운영 (현재는 서버 종료)
- 최종 모델: LightGBM (2025년 Hold-out RMSLE 0.166, 역별 R² 0.90~0.99)

<img src="img/main.jpg" width="800" alt="메인 화면">

## 시연 영상

[![지하철 혼잡도 예측 시연 영상](https://img.youtube.com/vi/avMtpPppTdU/hqdefault.jpg)](https://youtu.be/avMtpPppTdU)

## 내 담당 (전지웅) — 관리자 웹·백엔드, LightGBM 모델

- 관리자 페이지 5개 탭(홈·통계 대시보드·회원·행사·건의사항) 설계 및 구현
- 관리자 API 17개 개발 (통계 8 · 회원 4 · 행사 3 · 건의사항 2), JWT 권한으로 관리자만 접근
- Chart.js로 예측 통계, 모델 성능(MAE·RMSE), 2025년 실제값과 예측값 비교, 요일·월별 이용률, 시간대별 혼잡도 시각화
- 학습된 모델 파일과 검증 결과를 서버에서 바로 읽어 대시보드에 반영
- LightGBM을 Optuna로 튜닝해 비교한 7개 모델 중 검증 RMSLE 0.170으로 가장 좋아 최종 서비스 모델로 채택

| 관리자 대시보드 | 관리자 API (Swagger) |
|:---:|:---:|
| <img src="img/admin.jpg" width="480" alt="관리자 대시보드"> | <img src="img/admin1.jpg" width="320" alt="관리자 API"> |

## 주요 기능

| 구분 | 기능 |
|:---|:---|
| 사용자 | 회원가입·로그인(JWT), 역·날짜·시간별 승객 수와 혼잡도 예측 |
| 사용자 | 관심 역, 예측 기록 조회·삭제, 건의사항 등록과 처리 상태 확인 |
| 관리자 | 회원 권한·계정 상태·최근 로그인 관리 |
| 관리자 | 행사 등록·삭제(예측에 반영), 건의사항 처리 상태 변경 |
| 관리자 | 예측·시간대·월별·Hold-out 통계 대시보드 |

## 서비스 화면

| 예측 | 예측 결과 | 마이페이지 |
|:---:|:---:|:---:|
| <img src="img/predict.jpg" width="280" alt="예측"> | <img src="img/predict_play.jpg" width="280" alt="예측 결과"> | <img src="img/mypage.png" width="280" alt="마이페이지"> |

## 시스템 구조

<img src="img/architecture.png" width="900" alt="시스템 아키텍처">

```text
사용자 → 역·날짜·시간 선택 → FastAPI /api/predict
       → DB에서 외부 데이터 조회 → 공통 전처리(47개 피처)
       → LightGBM 추론 → 승객 수·혼잡도 반환 → 사용자별 예측 기록 저장
```

## 모델 결과

| 항목 | 결과 |
|:---|---:|
| 학습 데이터 | 2022~2025년, 290,522행 |
| 최종 피처 | 47개 |
| 비교 모델 | 7개 (LinearRegression, RandomForest, XGBoost, LightGBM, 앙상블 등) |
| 2024 Validation RMSLE | 0.170 |
| 2025 Hold-out RMSLE | 0.166 |

- 2022~2024년으로 학습하고, 2025년 전체를 모델 선택에 쓰지 않은 최종 평가용(Hold-out)으로 분리
- 과거 이용 통계 피처는 학습 구간에서만 만들어 미래 데이터가 섞이지 않도록 처리
- Optuna로 하이퍼파라미터 튜닝, MLflow로 실험 기록

## 기술 스택

| 영역 | 기술 |
|:---|:---|
| Backend | Python, FastAPI, SQLAlchemy, MySQL, PyJWT, Argon2·bcrypt |
| ML | Pandas, Scikit-learn, LightGBM, XGBoost, Optuna, MLflow |
| Frontend | HTML, CSS, JavaScript, Chart.js |
| Deploy | Railway, Gunicorn |

## 트러블슈팅

| 문제 | 해결 |
|:---|:---|
| 과거 통계 피처에 미래 데이터가 섞임 | 학습 구간에서만 통계를 만들고 OOF 방식으로 생성 |
| 데이터셋마다 역 이름 표기가 달라 JOIN 실패 | 역명 정규화 |
| 예측 기록·관심 역을 LocalStorage에 저장해 계정 간 공유됨 | DB 테이블로 옮겨 사용자별 저장 |
| 사용자가 건의사항 처리 여부를 알 수 없음 | 처리 상태 컬럼과 관리자용 상태 변경 API 추가 |
| 최근 로그인 시간이 기록되지 않음 | 로그인할 때마다 접속 시간 저장 |
| ORM 모델과 DB 테이블 구조가 달라 조회 오류 | 테이블 재생성으로 구조 일치 |
| Railway 배포 후 DB 연결 실패 | 누락된 환경변수 추가 |

## 팀원

| 이름 | 담당 | GitHub |
|:---|:---|:---|
| 서동명 (팀장) | 풀스택, 모델 비교·최종 튜닝 | [@tjehdaud01](https://github.com/tjehdaud01) |
| 김민지 | 프론트엔드, LinearRegression, 발표 자료 | [@gimm00999](https://github.com/gimm00999) |
| 김지수 | 프론트엔드, RandomForest | [@mister1321](https://github.com/mister1321) |
| 김태환 | DB·API, XGBoost | [@deartoms44](https://github.com/deartoms44) |
| 전지웅 | 관리자 웹·백엔드, LightGBM | [@hjiwoong](https://github.com/hjiwoong) |

## 상세 문서

데이터 구성, 피처 엔지니어링, 가설 검증(H1~H5), Optuna 탐색 범위, 역별 평가 결과, ERD, 전체 API 목록, 팀원 소감은 [docs/DETAILS.md](docs/DETAILS.md)에 정리되어 있습니다.
