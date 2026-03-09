"""
검색 엔진 스크래퍼 (DuckDuckGo HTML + 네이버 웹 검색)
- 공개 검색 결과 페이지에서 브랜드 홈페이지 URL 수집
- Rate limit 적용, 차단 시 graceful fallback
"""
import re
import time
import random
import logging
import requests
from urllib.parse import quote_plus
from bs4 import BeautifulSoup

import config
from scraper.utils import (
    clean_url, extract_domain, is_valid_brand_url,
)

logger = logging.getLogger(__name__)

_DDG_URL    = "https://html.duckduckgo.com/html/?q={query}&kl=kr-kr"
_NAVER_URL  = "https://search.naver.com/search.naver?where=web&query={query}"

# DuckDuckGo 결과 링크 패턴
_DDG_RESULT_RE = re.compile(r'uddg=([^&"]+)')


class SearchScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(config.HEADERS)

    def _get(self, url: str) -> str | None:
        try:
            time.sleep(random.uniform(config.REQUEST_DELAY_MIN, config.REQUEST_DELAY_MAX))
            resp = self.session.get(url, timeout=config.REQUEST_TIMEOUT)
            resp.raise_for_status()
            resp.encoding = resp.apparent_encoding or "utf-8"
            return resp.text
        except Exception as e:
            logger.warning(f"검색 요청 실패 [{url[:80]}]: {e}")
            return None

    # ── DuckDuckGo ────────────────────────────────────────────
    def _search_ddg(self, keyword: str, max_results: int) -> list[str]:
        url  = _DDG_URL.format(query=quote_plus(keyword))
        html = self._get(url)
        if not html:
            return []

        urls   = []
        seen   = set()
        soup   = BeautifulSoup(html, "lxml")

        for a in soup.select("a.result__a"):
            href = a.get("href", "")
            # DuckDuckGo wraps URLs in redirects
            m = _DDG_RESULT_RE.search(href)
            if m:
                from urllib.parse import unquote
                href = unquote(m.group(1))
            href = clean_url(href)
            domain = extract_domain(href)
            if domain and domain not in seen and is_valid_brand_url(href, config.EXCLUDED_DOMAINS):
                urls.append(href)
                seen.add(domain)
            if len(urls) >= max_results:
                break

        logger.info(f"DDG '{keyword}': {len(urls)}개 URL 수집")
        return urls

    # ── 네이버 웹검색 (폴백) ──────────────────────────────────
    def _search_naver(self, keyword: str, max_results: int) -> list[str]:
        url  = _NAVER_URL.format(query=quote_plus(keyword))
        html = self._get(url)
        if not html:
            return []

        urls = []
        seen = set()
        soup = BeautifulSoup(html, "lxml")

        # 네이버 웹 검색 결과 링크 선택자 (변경될 수 있음)
        selectors = [
            "a.link_tit",
            "div.total_wrap a[href]",
            "div.siteinfo a[href]",
            "li.bx a[href]",
        ]
        for sel in selectors:
            for a in soup.select(sel):
                href = clean_url(a.get("href", ""))
                domain = extract_domain(href)
                if domain and domain not in seen and is_valid_brand_url(href, config.EXCLUDED_DOMAINS):
                    urls.append(href)
                    seen.add(domain)
                if len(urls) >= max_results:
                    break
            if urls:
                break

        logger.info(f"Naver '{keyword}': {len(urls)}개 URL 수집")
        return urls

    # ── 공개 메서드 ───────────────────────────────────────────
    def search(self, keyword: str, max_results: int = 10) -> list[str]:
        """키워드 검색 → 브랜드 홈페이지 URL 리스트 반환"""
        # 1차: DuckDuckGo
        urls = self._search_ddg(keyword, max_results)
        if urls:
            return urls

        # 2차: 네이버 폴백
        logger.info("DDG 결과 없음 → 네이버 검색 시도")
        urls = self._search_naver(keyword, max_results)
        return urls
