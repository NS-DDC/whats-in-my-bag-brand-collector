"""
왓츠인마이백 PPL 협찬 영업용 브랜드 수집 프로그램
실행: python main.py
"""
import os
import sys
import time
import logging
from datetime import datetime

try:
    from colorama import init, Fore, Style
    init(autoreset=True)
except ImportError:
    class _Dummy:
        def __getattr__(self, _): return ""
    Fore = Style = _Dummy()

# ── 경로 설정 ─────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

import config
from db.manager import DatabaseManager
from scraper.homepage_scraper import HomepageScraper
from scraper.search_scraper import SearchScraper
from export.exporter import DataExporter

# ── 로깅 설정 ─────────────────────────────────────────────────

def setup_logging() -> str:
    os.makedirs(config.LOG_DIR,    exist_ok=True)
    os.makedirs(config.OUTPUT_DIR, exist_ok=True)
    log_file = os.path.join(
        config.LOG_DIR,
        f"brand_collector_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    )
    fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s")
    fh = logging.FileHandler(log_file, encoding="utf-8")
    fh.setFormatter(fmt)
    ch = logging.StreamHandler()
    ch.setFormatter(logging.Formatter("[%(levelname)s] %(message)s"))
    logging.basicConfig(level=logging.INFO, handlers=[fh, ch])
    return log_file


logger = logging.getLogger(__name__)

# ── UI 헬퍼 ──────────────────────────────────────────────────

def _hr(char="─", n=55):
    print(char * n)

def _header():
    print(f"\n{Fore.CYAN}{'='*55}")
    print("  브랜드 정보 수집 프로그램  v1.0")
    print("  왓츠인마이백 PPL 협찬 영업용")
    print(f"{'='*55}{Style.RESET_ALL}")

def _menu():
    print(f"\n{Fore.YELLOW}[ 메인 메뉴 ]{Style.RESET_ALL}")
    print("  1. URL 직접 입력 → 브랜드 정보 수집")
    print("  2. 키워드 검색   → 브랜드 URL 발굴 후 수집")
    print("  3. 카테고리 자동 → 전체 키워드 자동 수집")
    print("  4. 수집 현황 보기")
    print("  5. CSV  내보내기")
    print("  6. Excel 내보내기")
    print("  7. 종료")
    _hr()

def _ok(msg):   print(f"  {Fore.GREEN}✓ {msg}{Style.RESET_ALL}")
def _skip(msg): print(f"  {Fore.YELLOW}~ {msg}{Style.RESET_ALL}")
def _fail(msg): print(f"  {Fore.RED}✗ {msg}{Style.RESET_ALL}")


# ── 모드별 함수 ───────────────────────────────────────────────

def mode_url(db: DatabaseManager, scraper: HomepageScraper):
    """Mode 1: URL 리스트 직접 입력"""
    print(f"\n{Fore.GREEN}[URL 직접 입력 모드]{Style.RESET_ALL}")
    print("홈페이지 URL을 한 줄에 하나씩 입력하세요.")
    print("입력 완료 후 빈 줄 입력 시 수집 시작.\n")

    urls = []
    while True:
        raw = input("URL: ").strip()
        if not raw:
            break
        urls.append(raw if raw.startswith("http") else "https://" + raw)

    if not urls:
        print("URL 없음. 취소.")
        return

    category = input("카테고리 (예: 뷰티 / 리빙 / 건강기능식품): ").strip()
    success = fail = dup = 0

    for i, url in enumerate(urls, 1):
        print(f"\n[{i}/{len(urls)}] {url}")
        try:
            data = scraper.scrape(url, category)
            if not data:
                _fail("수집 실패 (페이지 로드 불가)")
                fail += 1
            elif db.insert_brand(data):
                _ok(f"{data['brand_name'] or url}  (점수: {data['priority_score']})")
                success += 1
            else:
                _skip("중복 (이미 수집된 URL)")
                dup += 1
        except Exception as e:
            logger.error(f"오류 [{url}]: {e}")
            _fail(str(e))
            fail += 1

    print(f"\n{Fore.CYAN}완료 ─ 성공:{success}  중복:{dup}  실패:{fail}{Style.RESET_ALL}")


def mode_keyword(db: DatabaseManager,
                 searcher: SearchScraper,
                 scraper: HomepageScraper):
    """Mode 2: 키워드 검색 후 수집"""
    print(f"\n{Fore.GREEN}[키워드 검색 모드]{Style.RESET_ALL}")
    keyword = input("검색 키워드 (예: 스킨케어 자사몰): ").strip()
    if not keyword:
        return
    category  = input("카테고리: ").strip()
    max_r_raw = input("최대 결과 수 (기본 10): ").strip()
    max_r     = int(max_r_raw) if max_r_raw.isdigit() else 10

    print(f"\n'{keyword}' 검색 중...")
    urls = searcher.search(keyword, max_results=max_r)

    if not urls:
        _fail("검색 결과 없음. 다른 키워드로 시도하거나 URL 직접 입력 모드를 사용하세요.")
        return

    print(f"{len(urls)}개 URL 발견 → 홈페이지 수집 시작...")
    success = fail = dup = 0

    for i, url in enumerate(urls, 1):
        print(f"\n[{i}/{len(urls)}] {url}")
        try:
            data = scraper.scrape(url, category)
            if not data:
                _fail("수집 실패")
                fail += 1
            elif db.insert_brand(data):
                _ok(f"{data['brand_name'] or url}  (점수: {data['priority_score']})")
                success += 1
            else:
                _skip("중복")
                dup += 1
        except Exception as e:
            logger.error(f"오류 [{url}]: {e}")
            _fail(str(e))
            fail += 1

    print(f"\n{Fore.CYAN}완료 ─ 성공:{success}  중복:{dup}  실패:{fail}{Style.RESET_ALL}")


def mode_auto(db: DatabaseManager,
              searcher: SearchScraper,
              scraper: HomepageScraper):
    """Mode 3: 카테고리별 자동 수집"""
    print(f"\n{Fore.GREEN}[카테고리 자동 수집]{Style.RESET_ALL}")
    cats = list(config.CATEGORIES.keys())

    for i, cat in enumerate(cats, 1):
        kw_cnt = len(config.CATEGORIES[cat])
        print(f"  {i}. {cat}  ({kw_cnt}개 키워드)")
    print(f"  {len(cats)+1}. 전체 카테고리")
    _hr()

    choice_raw = input("선택 (번호): ").strip()
    if not choice_raw.isdigit():
        return
    choice = int(choice_raw)

    if choice == len(cats) + 1:
        selected = dict(config.CATEGORIES)
    elif 1 <= choice <= len(cats):
        cat_name = cats[choice - 1]
        selected = {cat_name: config.CATEGORIES[cat_name]}
    else:
        print("올바른 번호를 입력하세요.")
        return

    max_raw = input("키워드당 최대 URL 수 (기본 5): ").strip()
    max_per = int(max_raw) if max_raw.isdigit() else 5

    total_success = 0

    for cat_name, keywords in selected.items():
        print(f"\n{Fore.CYAN}━━ [{cat_name}] ━━{Style.RESET_ALL}")
        for kw in keywords:
            print(f"  키워드: '{kw}'")
            try:
                urls = searcher.search(kw, max_results=max_per)
                for url in urls:
                    try:
                        data = scraper.scrape(url, cat_name)
                        if data and db.insert_brand(data):
                            _ok(f"{data['brand_name'] or url}")
                            total_success += 1
                        elif data:
                            _skip("중복")
                    except Exception as e:
                        logger.debug(f"스크래핑 오류 [{url}]: {e}")
            except Exception as e:
                logger.error(f"검색 오류 '{kw}': {e}")
            time.sleep(1)

    print(f"\n{Fore.CYAN}자동 수집 완료 ─ 총 {total_success}개 신규 수집{Style.RESET_ALL}")


def mode_view(db: DatabaseManager):
    """Mode 4: 수집 현황"""
    total = db.count_brands()
    print(f"\n{Fore.GREEN}[수집 현황]{Style.RESET_ALL}")
    print(f"  총 수집 브랜드: {Fore.CYAN}{total}개{Style.RESET_ALL}")
    if total == 0:
        return

    print("\n  카테고리별:")
    for cat, cnt in db.get_category_stats():
        label = cat or "(미분류)"
        print(f"    {label}: {cnt}개")

    yn = input("\n  최근 10개 상세 보기? (y/n): ").strip().lower()
    if yn == "y":
        print()
        _hr()
        for b in db.get_recent_brands(10):
            score = b.get("priority_score", 0)
            email = b.get("homepage_email") or b.get("business_email") or "(없음)"
            print(
                f"  [{b['category']}] {b['brand_name'] or '(미수집)'}"
                f"  점수:{score}"
                f"  {email}"
                f"\n    {b['homepage_url']}"
            )
        _hr()


def mode_export(db: DatabaseManager, exporter: DataExporter, fmt: str):
    """Mode 5/6: 내보내기"""
    brands = db.get_all_brands()
    if not brands:
        _fail("내보낼 데이터가 없습니다. 먼저 수집을 진행하세요.")
        return

    ts       = datetime.now().strftime("%Y%m%d_%H%M%S")
    ext      = "csv" if fmt == "csv" else "xlsx"
    filename = os.path.join(config.OUTPUT_DIR, f"brands_{ts}.{ext}")

    if fmt == "csv":
        exporter.to_csv(brands, filename)
    else:
        exporter.to_excel(brands, filename)

    _ok(f"저장 완료 → {filename}  ({len(brands)}개 브랜드)")


# ── 진입점 ───────────────────────────────────────────────────

def main():
    log_file = setup_logging()
    _header()
    print(f"  로그: {log_file}\n")

    db       = DatabaseManager(config.DB_PATH)
    scraper  = HomepageScraper()
    searcher = SearchScraper()
    exporter = DataExporter()

    while True:
        _menu()
        choice = input("선택 (1~7): ").strip()

        if   choice == "1": mode_url(db, scraper)
        elif choice == "2": mode_keyword(db, searcher, scraper)
        elif choice == "3": mode_auto(db, searcher, scraper)
        elif choice == "4": mode_view(db)
        elif choice == "5": mode_export(db, exporter, "csv")
        elif choice == "6": mode_export(db, exporter, "excel")
        elif choice == "7":
            print(f"\n{Fore.CYAN}프로그램 종료{Style.RESET_ALL}\n")
            break
        else:
            print(f"{Fore.RED}1~7 사이의 번호를 입력하세요.{Style.RESET_ALL}")


if __name__ == "__main__":
    main()
