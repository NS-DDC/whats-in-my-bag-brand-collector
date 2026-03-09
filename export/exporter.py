"""
CSV / Excel 내보내기
"""
import os
import logging
import pandas as pd

logger = logging.getLogger(__name__)

# 컬럼 한글 레이블 (CSV/Excel 헤더)
COLUMN_LABELS = {
    "id":               "번호",
    "brand_name":       "브랜드명",
    "company_name":     "사업자명",
    "homepage_url":     "홈페이지 URL",
    "homepage_email":   "홈페이지 공개 이메일",
    "business_email":   "사업자정보 이메일",
    "contact_page_url": "문의하기 페이지 URL",
    "youtube_url":      "유튜브 URL",
    "facebook_url":     "페이스북 URL",
    "kakao_url":        "카카오톡 채널 URL",
    "channel_email":    "채널 내 이메일",
    "instagram_url":    "인스타그램 URL",
    "category":         "카테고리",
    "main_product":     "대표 제품명",
    "source_url":       "수집 출처 URL",
    "priority_score":   "우선순위 점수 (0~10)",
    "notes":            "메모",
    "collected_at":     "수집 일시",
}


def _make_df(brands: list[dict]) -> pd.DataFrame:
    df = pd.DataFrame(brands)
    # 컬럼 순서 정렬
    ordered_cols = [c for c in COLUMN_LABELS if c in df.columns]
    df = df[ordered_cols]
    df.rename(columns=COLUMN_LABELS, inplace=True)
    return df


class DataExporter:
    def to_csv(self, brands: list[dict], filepath: str) -> str:
        os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)
        df = _make_df(brands)
        df.to_csv(filepath, index=False, encoding="utf-8-sig")
        logger.info(f"CSV 저장 완료: {filepath} ({len(df)}행)")
        return filepath

    def to_excel(self, brands: list[dict], filepath: str) -> str:
        os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)
        df = _make_df(brands)
        with pd.ExcelWriter(filepath, engine="openpyxl") as writer:
            df.to_excel(writer, index=False, sheet_name="브랜드목록")
            ws = writer.sheets["브랜드목록"]
            # 열 너비 자동 조정
            for col_cells in ws.iter_cols(min_row=1, max_row=1):
                col_letter = col_cells[0].column_letter
                max_len = max(
                    len(str(cell.value or ""))
                    for cell in ws[col_letter]
                )
                ws.column_dimensions[col_letter].width = min(max_len + 4, 50)
        logger.info(f"Excel 저장 완료: {filepath} ({len(df)}행)")
        return filepath
