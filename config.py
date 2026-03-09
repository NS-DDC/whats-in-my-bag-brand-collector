import os
from dotenv import load_dotenv

load_dotenv()

# ─── 경로 ────────────────────────────────────────────────────
DB_PATH     = "brands.db"
OUTPUT_DIR  = "output"
LOG_DIR     = "logs"

# ─── HTTP 요청 설정 ──────────────────────────────────────────
REQUEST_DELAY_MIN = 2.0   # 요청 사이 최소 대기(초)
REQUEST_DELAY_MAX = 4.5   # 요청 사이 최대 대기(초)
REQUEST_TIMEOUT   = 15
MAX_RETRIES       = 2

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/122.0.0.0 Safari/537.36"
    ),
    "Accept":          "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection":      "keep-alive",
    "DNT":             "1",
}

# ─── 카테고리별 검색 키워드 ──────────────────────────────────
CATEGORIES = {
    "뷰티": [
        "스킨케어 자사몰",
        "클렌저 브랜드 공식몰",
        "마스크팩 브랜드 자사몰",
        "뷰티디바이스 브랜드",
        "선크림 자사몰",
        "기초화장품 자체브랜드",
    ],
    "건강기능식품": [
        "이너뷰티 브랜드 자사몰",
        "건강기능식품 자사몰",
        "콜라겐 음료 브랜드",
        "다이어트 식품 자사몰",
        "홍삼 브랜드 공식몰",
    ],
    "식품": [
        "간편식 자사몰 브랜드",
        "건강간식 자사몰",
        "프리미엄 음료 브랜드",
        "유기농 식품 자사몰",
    ],
    "리빙": [
        "침구 브랜드 자사몰",
        "마사지기 브랜드 공식몰",
        "로봇청소기 자사몰",
        "홈케어 브랜드 공식몰",
        "소형가전 자사몰",
    ],
    "반려동물": [
        "펫푸드 브랜드 자사몰",
        "반려동물 용품 자사몰",
        "강아지 간식 브랜드",
        "고양이 용품 자사몰",
    ],
}

# ─── 제외할 도메인 (쇼핑몰 플랫폼·SNS 등) ────────────────────
EXCLUDED_DOMAINS = [
    "google.com", "naver.com", "daum.net",
    "youtube.com", "facebook.com", "instagram.com",
    "twitter.com", "x.com", "tiktok.com",
    "wikipedia.org", "namu.wiki",
    "coupang.com", "gmarket.co.kr", "11st.co.kr",
    "auction.co.kr", "interpark.com", "wemakeprice.com",
    "tmon.co.kr", "bunjang.co.kr", "당근마켓",
    "smartstore.naver.com", "blog.naver.com",
    "post.naver.com", "cafe.naver.com",
    "brunch.co.kr", "tistory.com",
    "oliveyoung.co.kr", "hwahae.co.kr", "glowpick.com",
    "github.com", "notion.so", "duckduckgo.com",
]

# ─── 제외할 키워드 (콘텐츠 내 위험 품목 필터) ────────────────
EXCLUDED_KEYWORDS = [
    "성인", "주류", "담배", "니코틴", "의료기기",
    "병원", "클리닉", "adult", "alcohol", "tobacco",
]

# ─── PPL 흔적 탐지 키워드 (우선순위 점수 계산용) ─────────────
PPL_SIGNAL_KEYWORDS = [
    "협찬", "PPL", "광고", "유료광고 포함", "브랜드 협업",
    "파트너십", "공동 프로모션", "인플루언서",
    "콜라보", "sponsored", "partnership",
]
