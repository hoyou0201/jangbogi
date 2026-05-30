"""11번가 어댑터 — 공식 '11번가 오픈 API' 연동 (상품 검색).

11번가 오픈API는 XML로 응답하며, 상품 검색 결과에 정상가(ProductPrice)와
판매가(SalePrice)가 함께 온다. 둘이 다르면 할인율을 계산할 수 있다.
검색 전용 소스로 동작하며 always_show=True.

API 문서: https://openapi.11st.co.kr  (apiCode=ProductSearch)
키(ELEVENST_API_KEY)가 없으면 빈 결과를 돌려준다.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
from typing import List, Optional

from .base import StoreAdapter
from ..models import DealItem, StoreType
from .. import config

_ENDPOINT = "http://openapi.11st.co.kr/openapi/OpenApiService.tmall"


def _to_int(text: Optional[str]) -> int:
    if not text:
        return 0
    digits = "".join(ch for ch in text if ch.isdigit())
    return int(digits) if digits else 0


class ElevenstAdapter(StoreAdapter):
    store_name = "11번가"
    store_type = StoreType.ONLINE

    def fetch(self, context=None) -> List[DealItem]:
        if not config.has_elevenst():
            return []  # 검색 전용 소스
        try:
            import requests  # 지연 임포트

            keyword = getattr(context, "keyword", "") or ""
            keywords = [keyword] if keyword else config.WATCH_KEYWORDS
            items: List[DealItem] = []
            for kw in keywords:
                items.extend(self._search(requests, kw))
            return items
        except Exception as exc:
            print(f"[warn] 11번가 오픈API 실패: {exc}")
            return []

    def _search(self, requests, keyword: str, page_size: int = 5) -> List[DealItem]:
        params = {
            "key": config.ELEVENST_API_KEY,
            "apiCode": "ProductSearch",
            "keyword": keyword,
            "pageSize": page_size,
        }
        resp = requests.get(_ENDPOINT, params=params, timeout=10)
        resp.raise_for_status()
        root = ET.fromstring(resp.content)  # 인코딩 선언을 따라 파싱

        out: List[DealItem] = []
        for p in root.iter("Product"):
            sale = _to_int(p.findtext("SalePrice"))
            original = _to_int(p.findtext("ProductPrice"))
            if sale <= 0:
                continue
            out.append(
                DealItem(
                    store=self.store_name,
                    store_type=self.store_type,
                    name=(p.findtext("ProductName") or "").strip(),
                    sale_price=sale,
                    original_price=original if original > sale else None,
                    category="기타",
                    url=p.findtext("DetailPageUrl") or "",
                    thumbnail=p.findtext("ProductImage") or "",
                    always_show=True,
                    source="11번가 오픈API",
                    note="11번가 검색",
                )
            )
        return out
