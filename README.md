# 브랜드 정보 수집 프로그램

> **왓츠인마이백** PPL 협찬 영업용 — 공개 웹페이지 기반 브랜드 발굴 & 연락처 자동 수집 도구

![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python)
![License](https://img.shields.io/badge/License-MIT-green)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Mac%20%7C%20Linux-lightgrey)

---

## 목적

유튜브 채널 **전대미문스튜디오** 의 PPL 콘텐츠 '왓츠인마이백' 협찬 영업을 위해
브랜드 홈페이지에 **공개된** 연락처·SNS·사업자 정보를 자동으로 수집합니다.

- 로그인 불필요 · 비공개 데이터 접근 없음
- 서버 비용 0원 — 로컬 PC에서만 실행
- 결과는 CSV / Excel 파일로 저장

---

## 수집 항목

| 항목 | 설명 |
|------|------|
| 브랜드명 | 홈페이지 메타태그 / 타이틀 추출 |
| 사업자명 | 푸터 사업자 정보 영역 추출 |
| 홈페이지 URL | 수집 대상 URL |
| 홈페이지 공개 이메일 | 페이지 내 공개 이메일 |
| 사업자정보 이메일 | 푸터 사업자 영역 이메일 |
| 문의하기 페이지 URL | 고객센터·문의 링크 |
| 유튜브 URL | 공개 유튜브 채널 |
| 페이스북 URL | 공개 페이스북 페이지 |
| 카카오톡 채널 URL | pf.kakao.com 링크 |
| 인스타그램 URL | 공개 인스타그램 |
| 카테고리 | 뷰티·건강기능식품·식품·리빙·반려동물 |
| 대표 제품명 | og:description / meta description |
| 우선순위 점수 | PPL 협찬 가능성 자동 점수 (0~10) |
| 수집 출처 URL | 원본 URL |
| 수집 일시 | 자동 기록 |

---

## 폴더 구조

```
brand-collector/
├── main.py                  ← 실행 진입점 (CLI 메뉴)
├── config.py                ← 설정 (카테고리·키워드·딜레이 등)
├── .env.example             ← 환경변수 예시 (API 키 선택)
├── run.bat                  ← Windows 더블클릭 실행 파일
├── requirements.txt
├── scraper/
│   ├── homepage_scraper.py  ← 홈페이지 스크래핑
│   ├── search_scraper.py    ← DuckDuckGo / 네이버 검색
│   └── utils.py             ← 이메일·소셜링크 추출 유틸
├── db/
│   └── manager.py           ← SQLite CRUD (중복 자동 제거)
├── export/
│   └── exporter.py          ← CSV / Excel 내보내기
├── logs/                    ← 실행 로그 자동 저장
└── output/                  ← CSV / Excel 결과 저장
```

---

## 설치

### 1. Python 설치 (없을 경우)

[https://www.python.org/downloads/](https://www.python.org/downloads/) → **Python 3.11 이상** 설치
설치 시 **"Add Python to PATH"** 체크 필수

### 2. 패키지 설치

```bash
# 프로젝트 폴더로 이동 후 실행
pip install -r requirements.txt
```

---

## 실행

### Windows (더블클릭)
```
run.bat 파일 더블클릭
```

### 명령 프롬프트 / 터미널
```bash
python main.py
```

---

## 사용 방법

프로그램 실행 후 메뉴가 표시됩니다.

```
[ 메인 메뉴 ]
  1. URL 직접 입력 → 브랜드 정보 수집
  2. 키워드 검색   → 브랜드 URL 발굴 후 수집
  3. 카테고리 자동 → 전체 키워드 자동 수집
  4. 수집 현황 보기
  5. CSV  내보내기
  6. Excel 내보내기
  7. 종료
```

### 메뉴 1 — URL 직접 입력 (추천 시작점)

협찬 후보 브랜드 홈페이지를 직접 붙여넣기:

```
URL: https://www.somebrand.co.kr
URL: https://www.anotherbrand.com
URL: (빈 줄 → 수집 시작)
카테고리: 뷰티
```

### 메뉴 2 — 키워드 검색

DuckDuckGo 검색으로 브랜드 홈페이지 URL을 자동 발굴:

```
검색 키워드: 스킨케어 자사몰
카테고리: 뷰티
최대 결과 수: 10
```

### 메뉴 3 — 카테고리 자동 수집

`config.py` 에 정의된 카테고리·키워드를 자동으로 순회하며 수집.

### 메뉴 5/6 — 내보내기

`output/` 폴더에 날짜_시간 형식으로 파일 생성:

```
output/brands_20240315_142500.csv
output/brands_20240315_142500.xlsx
```

---

## 우선순위 점수 기준 (0~10)

| 항목 | 점수 |
|------|------|
| 공개 이메일 존재 | +2 |
| 유튜브 채널 존재 | +2 |
| 인스타그램 존재 | +1 |
| 카카오톡 채널 존재 | +1 |
| 페이스북 존재 | +1 |
| 문의하기 페이지 존재 | +1 |
| PPL·협찬 흔적 키워드 | +1 |
| **최대** | **10** |

---

## 수집 대상 카테고리

| 카테고리 | 키워드 예시 |
|----------|-----------|
| 뷰티 | 스킨케어 자사몰, 클렌저 브랜드 공식몰 |
| 건강기능식품 | 이너뷰티 브랜드, 콜라겐 음료 브랜드 |
| 식품 | 간편식 자사몰, 프리미엄 음료 브랜드 |
| 리빙 | 침구 브랜드 자사몰, 마사지기 브랜드 |
| 반려동물 | 펫푸드 브랜드, 강아지 간식 브랜드 |

`config.py` 의 `CATEGORIES` 딕셔너리에서 자유롭게 키워드 추가 가능

---

## 윤리 & 법적 고지

- 공개 웹페이지 텍스트만 수집 (robots.txt 미차단 영역)
- 로그인·회원 데이터·비공개 API 접근 없음
- 요청 사이 2~4.5초 딜레이 적용 (서버 부하 최소화)
- 수집된 이메일은 스팸 발송 목적 사용 금지
- 개인정보보호법에 따라 수집·보관·활용 책임은 사용자에게 있음

---

## 라이선스

MIT License
