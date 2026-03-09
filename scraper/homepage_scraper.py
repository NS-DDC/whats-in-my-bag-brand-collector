"""
브랜드 홈페이지 스크래퍼
- 이메일, 소셜 링크, 사업자 정보, 대표 상품 추출
"""
import re
import time
import random
import logging
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

import config
from scraper.utils import (
    extract_emails, extract_social_links,
    clean_url, calc_priority_score,
)

logger = logging.getLogger(__name__)

_CONTACT_KEYWORDS = ["문의", "고객센터", "연락처", "contact", "inquiry", "support", "cs"]
_COMPANY_PATTERNS = [
    re.compile(r"(?:상호|상호명)[:\s]*([^\n<｜|]{2,30})"),
    re.compile(r"(?:대표(?:자)?)[:\s]*([^\n<｜|]{2,20})"),
    re.compile(r"(?:법인명)[:\s]*([^\n<｜|]{2,30})"),
]
_BIZ_EMAIL_SECTION_KEYWORDS = ["사업자", "대표", "이메일", "e-mail", "email"]


class HomepageScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(config.HEADERS)

    # ── 내부 헬퍼 ─────────────────────────────────────────────
    def _get(self, url: str) -> str | None:
        for attempt in range(config.MAX_RETRIES):
            try:
                delay = random.uniform(config.REQUEST_DELAY_MIN, config.REQUEST_DELAY_MAX)
                time.sleep(delay)
                resp = self.session.get(url, timeout=config.REQUEST_TIMEOUT, allow_redirects=True)
                resp.raise_for_status()
                resp.encoding = resp.apparent_encoding or "utf-8"
                return resp.text
            except requests.exceptions.TooManyRedirects:
                logger.warning(f"Too many redirects: {url}")
                return None
            except Exception as e:
                logger.debug(f"Fetch attempt {attempt+1} failed [{url}]: {e}")
                time.sleep(2)
        return None

    def _find_contact_url(self, soup: BeautifulSoup, base_url: str) -> str:
        for tag in soup.find_all("a", href=True):
            text = tag.get_text(strip=True).lower()
            href = tag["href"].lower()
            if any(kw in text or kw in href for kw in _CONTACT_KEYWORDS):
                return clean_url(urljoin(base_url, tag["href"]))
        return ""

    def _extract_brand_name(self, soup: BeautifulSoup) -> str:
        for prop in ["og:site_name", "og:title"]:
            tag = soup.find("meta", property=prop)
            if tag and tag.get("content"):
                name = tag["content"].split("|")[0].split("-")[0].strip()
                if name:
                    return name
        title = soup.find("title")
        if title:
            return title.get_text().split("|")[0].split("-")[0].strip()
        return ""

    def _extract_company_name(self, soup: BeautifulSoup) -> str:
        footer = soup.find("footer") or soup
        text = footer.get_text(" ", strip=True)
        for pattern in _COMPANY_PATTERNS:
            m = pattern.search(text)
            if m:
                return m.group(1).strip()
        return ""

    def _extract_main_product(self, soup: BeautifulSoup) -> str:
        for prop in ["og:description"]:
            tag = soup.find("meta", property=prop)
            if tag and tag.get("content"):
                return tag["content"][:100].strip()
        tag = soup.find("meta", attrs={"name": "description"})
        if tag and tag.get("content"):
            return tag["content"][:100].strip()
        return ""

    def _extract_biz_area_email(self, soup: BeautifulSoup) -> str:
        """사업자정보 영역(footer 등)에서 이메일 추출"""
        footer = soup.find("footer")
        area = footer or soup
        text = area.get_text(" ", strip=True)
        # 사업자 키워드 주변 텍스트만 탐색
        for kw in _BIZ_EMAIL_SECTION_KEYWORDS:
            idx = text.lower().find(kw)
            if idx != -1:
                snippet = text[max(0, idx-50): idx+200]
                emails = extract_emails(snippet)
                if emails:
                    return emails[0]
        return ""

    # ── 공개 메서드 ───────────────────────────────────────────
    def scrape(self, url: str, category: str = "") -> dict | None:
        logger.info(f"스크래핑 시작: {url}")
        html = self._get(url)
        if not html:
            logger.warning(f"페이지 로드 실패: {url}")
            return None

        soup = BeautifulSoup(html, "lxml")
        full_text = soup.get_text(" ", strip=True)

        # 이메일
        all_emails = extract_emails(full_text)
        biz_email  = self._extract_biz_area_email(soup)

        # 문의 페이지
        contact_url = self._find_contact_url(soup, url)
        contact_emails: list[str] = []
        if contact_url and contact_url != url:
            c_html = self._get(contact_url)
            if c_html:
                c_soup = BeautifulSoup(c_html, "lxml")
                contact_emails = extract_emails(c_soup.get_text(" ", strip=True))

        # 소셜 링크
        social = extract_social_links(html)

        # 기본 정보
        brand_name   = self._extract_brand_name(soup)
        company_name = self._extract_company_name(soup)
        main_product = self._extract_main_product(soup)

        # 이메일 정리: homepage_email(첫 번째), business_email(사업자 영역 or 문의페이지)
        homepage_email = all_emails[0] if all_emails else ""
        business_email = biz_email or (contact_emails[0] if contact_emails else "")
        channel_email  = contact_emails[1] if len(contact_emails) > 1 else ""

        data = {
            "brand_name":      brand_name,
            "company_name":    company_name,
            "homepage_url":    url,
            "homepage_email":  homepage_email,
            "business_email":  business_email,
            "contact_page_url": contact_url,
            "youtube_url":     social.get("youtube_url", ""),
            "facebook_url":    social.get("facebook_url", ""),
            "kakao_url":       social.get("kakao_url", ""),
            "channel_email":   channel_email,
            "instagram_url":   social.get("instagram_url", ""),
            "category":        category,
            "main_product":    main_product,
            "source_url":      url,
        }

        data["priority_score"] = calc_priority_score(data, config.PPL_SIGNAL_KEYWORDS)
        return data
