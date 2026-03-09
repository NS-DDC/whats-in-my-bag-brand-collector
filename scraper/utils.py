"""
공통 유틸리티: 이메일 추출, 소셜 링크 추출, URL 검증
"""
import re
import logging
from urllib.parse import urlparse

logger = logging.getLogger(__name__)

# ─── 이메일 패턴 ─────────────────────────────────────────────
_EMAIL_RE = re.compile(
    r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}"
)
_EMAIL_JUNK = [
    "noreply", "no-reply", "example", "test@", "dummy",
    "@sentry", "@email.com", "webmaster@", "abuse@",
]

# ─── 소셜 링크 패턴 ──────────────────────────────────────────
_SOCIAL_PATTERNS = {
    "youtube_url":   re.compile(r"https?://(?:www\.)?youtube\.com/(?:c/|channel/|@|user/)[\w\-@%.]+", re.I),
    "instagram_url": re.compile(r"https?://(?:www\.)?instagram\.com/[\w.\-]+", re.I),
    "facebook_url":  re.compile(r"https?://(?:www\.)?facebook\.com/[\w.\-]+", re.I),
    "kakao_url":     re.compile(r"https?://pf\.kakao\.com/[\w\-]+", re.I),
}


def extract_emails(text: str) -> list[str]:
    """텍스트에서 유효한 이메일 목록 반환 (중복·쓰레기 제거)"""
    found = _EMAIL_RE.findall(text)
    results = []
    seen = set()
    for email in found:
        e = email.lower()
        if e in seen:
            continue
        if any(j in e for j in _EMAIL_JUNK):
            continue
        if len(e) > 80:
            continue
        seen.add(e)
        results.append(e)
    return results


def extract_social_links(html_text: str) -> dict:
    """HTML 전체 텍스트에서 소셜 링크 추출"""
    result = {k: "" for k in _SOCIAL_PATTERNS}
    for key, pattern in _SOCIAL_PATTERNS.items():
        match = pattern.search(html_text)
        if match:
            url = match.group(0).rstrip("\"'>/")
            result[key] = url
    return result


def clean_url(url: str) -> str:
    url = url.strip().rstrip("/")
    if url and not url.startswith("http"):
        url = "https://" + url
    return url


def extract_domain(url: str) -> str:
    try:
        return urlparse(url).netloc.lower()
    except Exception:
        return ""


def is_valid_brand_url(url: str, excluded_domains: list) -> bool:
    """수집 대상으로 적합한 URL인지 검증"""
    if not url or not url.startswith("http"):
        return False
    domain = extract_domain(url)
    if not domain:
        return False
    for excl in excluded_domains:
        if excl in domain:
            return False
    return True


def calc_priority_score(data: dict, ppl_keywords: list) -> int:
    """PPL 협찬 가능성 점수 0~10 계산"""
    score = 0
    text = " ".join(str(v) for v in data.values()).lower()

    if data.get("homepage_email") or data.get("business_email"):
        score += 2
    if data.get("instagram_url"):
        score += 1
    if data.get("youtube_url"):
        score += 2
    if data.get("kakao_url"):
        score += 1
    if data.get("facebook_url"):
        score += 1
    for kw in ppl_keywords:
        if kw.lower() in text:
            score += 1
            break
    if data.get("contact_page_url"):
        score += 1
    return min(score, 10)
