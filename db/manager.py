"""
SQLite 데이터베이스 관리
- 브랜드 데이터 CRUD
- 중복 제거 (homepage_url UNIQUE)
"""
import sqlite3
import logging
from datetime import datetime
from contextlib import contextmanager

logger = logging.getLogger(__name__)

_DDL = """
CREATE TABLE IF NOT EXISTS brands (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    brand_name       TEXT,
    company_name     TEXT,
    homepage_url     TEXT UNIQUE NOT NULL,
    homepage_email   TEXT,
    business_email   TEXT,
    contact_page_url TEXT,
    youtube_url      TEXT,
    facebook_url     TEXT,
    kakao_url        TEXT,
    channel_email    TEXT,
    instagram_url    TEXT,
    category         TEXT,
    main_product     TEXT,
    source_url       TEXT,
    priority_score   INTEGER DEFAULT 0,
    notes            TEXT,
    collected_at     TEXT
);
"""

_COLUMNS = [
    "brand_name", "company_name", "homepage_url",
    "homepage_email", "business_email", "contact_page_url",
    "youtube_url", "facebook_url", "kakao_url",
    "channel_email", "instagram_url", "category",
    "main_product", "source_url", "priority_score",
    "notes", "collected_at",
]


class DatabaseManager:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self._init_db()

    @contextmanager
    def _conn(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    def _init_db(self):
        with self._conn() as conn:
            conn.executescript(_DDL)
        logger.debug(f"DB 초기화 완료: {self.db_path}")

    # ── 삽입 ─────────────────────────────────────────────────
    def insert_brand(self, data: dict) -> bool:
        """중복(homepage_url) 무시하고 삽입. 성공 시 True."""
        data.setdefault("collected_at", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        data.setdefault("notes", "")
        data.setdefault("priority_score", 0)

        placeholders = ", ".join("?" for _ in _COLUMNS)
        cols         = ", ".join(_COLUMNS)
        values       = [data.get(c, "") for c in _COLUMNS]

        sql = f"INSERT OR IGNORE INTO brands ({cols}) VALUES ({placeholders})"
        try:
            with self._conn() as conn:
                cur = conn.execute(sql, values)
                return cur.rowcount > 0
        except Exception as e:
            logger.error(f"DB 삽입 오류: {e}")
            return False

    # ── 조회 ─────────────────────────────────────────────────
    def get_all_brands(self) -> list[dict]:
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT * FROM brands ORDER BY priority_score DESC, collected_at DESC"
            ).fetchall()
        return [dict(r) for r in rows]

    def get_recent_brands(self, n: int = 10) -> list[dict]:
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT * FROM brands ORDER BY collected_at DESC LIMIT ?", (n,)
            ).fetchall()
        return [dict(r) for r in rows]

    def get_category_stats(self) -> list[tuple]:
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT category, COUNT(*) as cnt FROM brands GROUP BY category ORDER BY cnt DESC"
            ).fetchall()
        return [(r["category"], r["cnt"]) for r in rows]

    def count_brands(self) -> int:
        with self._conn() as conn:
            row = conn.execute("SELECT COUNT(*) FROM brands").fetchone()
        return row[0]

    # ── 업데이트 ─────────────────────────────────────────────
    def update_notes(self, brand_id: int, notes: str):
        with self._conn() as conn:
            conn.execute(
                "UPDATE brands SET notes=? WHERE id=?", (notes, brand_id)
            )

    def update_priority(self, brand_id: int, score: int):
        with self._conn() as conn:
            conn.execute(
                "UPDATE brands SET priority_score=? WHERE id=?", (score, brand_id)
            )
