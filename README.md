# E-commerce Customer Analytics

## 1. 프로젝트 개요

이커머스 거래 데이터를 기반으로 고객의 구매 특성과 서비스 운영 과정에서 발생하는 문제를 탐색하고, 데이터에 근거한 개선 방안을 제안하는 데이터 분석 프로젝트이다.

특정 분석 결과를 사전에 가정하지 않고, 데이터 구조 파악 및 탐색적 데이터 분석을 통해 구체적인 문제를 발견하는 것을 목표로 한다.

### 프로젝트 목표

- 관계형 데이터베이스 설계 및 SQL 활용
- 데이터 품질 검증 및 전처리
- 탐색적 데이터 분석을 통한 문제 발견
- 가설 수립 및 통계적 검증
- 데이터 기반 의사결정 및 개선 방안 제안

## 2. 데이터셋

**Brazilian E-Commerce Public Dataset by Olist**

- 출처: [Kaggle - Brazilian E-Commerce](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)
- 데이터 수집 기간: 2016~2018년
- 주문 기록: 99,441건
- 고유 고객 식별값: 96,096개
- 전체 테이블: 9개

### 데이터셋 구성

| 테이블 | 행 수 | 컬럼 수 | 설명 |
|---|---:|---:|---|
| Orders | 99,441 | 8 | 주문 상태 및 배송 정보 |
| Customers | 99,441 | 5 | 고객 식별 및 지역 정보 |
| Order Items | 112,650 | 7 | 주문 상품 및 가격 정보 |
| Order Payments | 103,886 | 5 | 결제 방식 및 금액 |
| Order Reviews | 99,224 | 7 | 고객 리뷰 및 만족도 |
| Products | 32,951 | 9 | 상품 분류 및 물리적 정보 |
| Sellers | 3,095 | 4 | 판매자 및 지역 정보 |
| Geolocation | 1,000,163 | 5 | 우편번호 및 좌표 정보 |
| Category Translation | 71 | 2 | 상품 카테고리 영문 번역 |

## 3. 테이블 관계도 (ERD)

기본키 후보, 참조 무결성 및 카디널리티 검증 결과를 기반으로 작성한 논리적 테이블 관계도이다.

```mermaid
erDiagram
    CUSTOMERS ||..|| ORDERS : customer_id

    ORDERS ||--o{ ORDER_ITEMS : order_id
    ORDERS ||--o{ ORDER_PAYMENTS : order_id
    ORDERS ||--o{ ORDER_REVIEWS : order_id

    PRODUCTS ||..|{ ORDER_ITEMS : product_id
    SELLERS ||..|{ ORDER_ITEMS : seller_id

    CATEGORY_TRANSLATION |o..|{ PRODUCTS : category_name

    CUSTOMERS }o..o{ GEOLOCATION : zip_prefix
    SELLERS }o..o{ GEOLOCATION : zip_prefix

    ORDERS {
        string order_id PK
        string customer_id FK
        string order_status
    }

    CUSTOMERS {
        string customer_id PK
        string customer_unique_id
        int customer_zip_code_prefix
        string customer_state
    }

    ORDER_ITEMS {
        string order_id PK, FK
        int order_item_id PK
        string product_id FK
        string seller_id FK
        float price
        float freight_value
    }

    ORDER_PAYMENTS {
        string order_id PK, FK
        int payment_sequential PK
        string payment_type
        int payment_installments
        float payment_value
    }

    ORDER_REVIEWS {
        string review_id PK
        string order_id PK, FK
        int review_score
    }

    PRODUCTS {
        string product_id PK
        string product_category_name
        float product_weight_g
    }

    SELLERS {
        string seller_id PK
        int seller_zip_code_prefix
        string seller_state
    }

    GEOLOCATION {
        int geolocation_zip_code_prefix
        float geolocation_lat
        float geolocation_lng
    }

    CATEGORY_TRANSLATION {
        string product_category_name PK
        string product_category_name_english
    }
```

### 주요 관계 및 설계 고려사항

- Orders와 Customers는 1:1 관계이다.
- Orders와 Items, Payments, Reviews는 1:N 관계이다.
- Order Items는 Products 및 Sellers를 참조한다.
- 주문 하위 테이블을 직접 연결할 경우 중복 집계가 발생할 수 있다.
- Geolocation은 우편번호 기준 다대다 관계이므로 분석용 참조 테이블 구축이 필요하다.
- Category Translation에는 일부 상품 카테고리의 번역 정보가 존재하지 않는다.

현재 관계도는 원본 데이터의 논리적 구조를 나타내며, PK 및 FK는 검증된 설계 후보를 의미한다. 최종 물리적 테이블 구조는 PostgreSQL 구축 단계에서 결정한다.

## 4. 데이터 이해 및 품질 검증

### Chapter 01. 데이터 이해 및 구조 파악

[분석 노트북 확인](notebooks/01_data_understanding.ipynb)

#### 수행 내용

- 전체 9개 테이블의 구조 및 컬럼 의미 파악
- 결측치, 고유값, 중복 및 주요 분포 확인
- 기본키 후보 검증
- 외래키 및 참조 관계 검증
- 카디널리티 및 JOIN 결과 행 수 검증
- 논리적 테이블 관계도 작성

#### 주요 검증 결과

| 검증 항목 | 결과 |
|---|---|
| 기본키 후보 | 9개 테이블 중 8개 조건 충족 |
| 핵심 참조 관계 | 6개 관계에서 100% 일치 |
| 상품 기록이 없는 주문 | 775건 |
| 결제 기록이 없는 주문 | 1건 |
| 리뷰 기록이 없는 주문 | 768건 |
| 상품 등록 정보 결측 | 610개 |
| 상품 물리적 정보 결측 | 2개 |
| 카테고리 번역 누락 | 2개 카테고리, 13개 상품 |
| Geolocation 완전 중복 | 261,831행 |
| 고객 우편번호 참조 불일치 | 278건 |
| 판매자 우편번호 참조 불일치 | 7건 |

#### JOIN 구조 검증

| 연결 관계 | 카디널리티 | LEFT JOIN 예상 행 수 | 증가 배율 |
|---|---|---:|---:|
| Orders - Customers | 1:1 | 99,441 | 1.0000 |
| Orders - Items | 1:N | 113,425 | 1.1406 |
| Orders - Payments | 1:N | 103,887 | 1.0447 |
| Orders - Reviews | 1:N | 99,992 | 1.0055 |
| Customers - Geolocation | N:M | 15,083,733 | 151.6853 |
| Sellers - Geolocation | N:M | 435,094 | 140.5796 |
| Items - Payments | N:M | 117,604 | 1.0440 |
| Items - Reviews | N:M | 113,314 | 1.0059 |

키별 빈도를 기반으로 JOIN 결과 행 수를 계산하였다.

Geolocation을 원본 상태로 연결할 경우 대규모 행 증가가 발생하며, 주문 하위 테이블 간 직접 JOIN에서도 중복 집계 위험이 확인되었다.

향후 분석에서는 분석 단위를 명확하게 설정하고, 필요한 경우 사전 집계 및 참조 테이블 구축을 통해 해당 문제를 방지한다.

## 5. 분석 가능 영역

데이터 구조를 기반으로 다음과 같은 분석 가능 영역을 확인하였다.

- 주문 및 판매 추세 분석
- 고객 재구매 및 리텐션 분석
- 상품 카테고리별 판매 특성 분석
- 결제 방식 및 할부 이용 특성 분석
- 배송 기간 및 고객 만족도 분석
- 고객과 판매자의 지역별 특성 분석

구체적인 분석 주제는 데이터 전처리 및 탐색적 데이터 분석 이후 선정한다.

### 데이터의 한계

본 데이터셋은 주문 및 거래 기록을 중심으로 구성되어 있다.

방문, 상품 노출, 클릭 및 장바구니 등의 행동 기록이 존재하지 않으므로 구매 전환율 및 장바구니 이탈률을 직접적으로 분석하기 어렵다.

## 6. 기술 스택

### Language & Database

- Python
- SQL
- PostgreSQL

### Data Analysis & Visualization

- Pandas / NumPy
- Matplotlib / Seaborn
- SciPy / Statsmodels

### Database Connection

- SQLAlchemy / Psycopg

### Development Environment

- Jupyter Notebook
- WSL / Ubuntu
- VS Code / DBeaver
- Git / GitHub

## 7. 프로젝트 구조

```text
ecommerce-analytics/
├── data/
│   ├── raw/
│   └── processed/
├── notebooks/
│   └── 01_data_understanding.ipynb
├── sql/
├── src/
│   ├── database.py
│   └── test_connection.py
├── reports/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

원본 데이터, 전처리 데이터, 가상환경 및 데이터베이스 접속 정보는 GitHub에 업로드하지 않는다.

## 8. 진행 상황

### 개발 환경 구축

- [x] WSL 및 Python 개발 환경 구축
- [x] PostgreSQL 설치 및 데이터베이스 생성
- [x] Python 및 PostgreSQL 연동
- [x] GitHub 저장소 구축
- [x] 데이터셋 선정 및 확보

### Chapter 01. 데이터 이해 및 구조 파악

- [x] 데이터 로드 및 전체 구조 파악
- [x] 개별 테이블 탐색
- [x] 기본키 후보 검증
- [x] 외래키 및 참조 관계 검증
- [x] JOIN 및 카디널리티 검증
- [x] 논리적 테이블 관계도 작성
- [x] 데이터 품질 종합 정리

### Chapter 02. 데이터 전처리 및 PostgreSQL 구축

- [ ] 데이터 유효성 추가 검증
- [ ] 결측치 및 이상치 처리 기준 설정
- [ ] 데이터 타입 및 명칭 표준화
- [ ] 데이터베이스 스키마 설계
- [ ] 데이터 적재 및 무결성 검증

### Chapter 03. 탐색적 데이터 분석 (EDA)

- [ ] SQL 기반 데이터 탐색
- [ ] 주요 지표 및 분포 분석
- [ ] Python 기반 데이터 시각화

### Chapter 04. 문제 발견 및 분석 주제 선정

- [ ] 분석 후보 문제 도출
- [ ] 분석 주제 선정
- [ ] 분석 지표 및 가설 정의

### Chapter 05. 심층 분석 및 가설 검증

- [ ] 심층 데이터 분석
- [ ] 통계적 가설 검증
- [ ] 분석 결과 해석 및 한계 검토

### Chapter 06. 개선 방안 및 결과 보고서

- [ ] 데이터 기반 개선 방안 제안
- [ ] 분석 결과 및 시각화 정리
- [ ] 최종 프로젝트 보고서 작성
