"""네이버쇼핑 어댑터 — 공식 '네이버 검색 API(쇼핑)' 연동.

네이버 쇼핑은 '정상가/할인율'을 주지 않고 최저가(lprice)와 판매몰을 준다.
그래서 이 어댑터는 '딜 피드'가 아니라 '가격 검색/비교' 소스로 동작한다.
  - 검색어가 있으면: 그 검색어로 최저가 상품들을 가져온다.
  - 검색어가 없으면: config.WATCH_KEYWORDS(관심 키워드)로 대표 최저가를 가져온다.
반환 항목은 always_show=True 라서 '온라인 특가만' 필터를 우회해 항상 보인다.

API 문서: https://developers.naver.com/docs/serviceapi/search/shopping/shopping.md
키(NAVER_CLIENT_ID/SECRET)가 없으면 빈 결과를 돌려준다(검색 전용 소스).
"""

from __future__ import annotations

import html
import re
from typing import List

from .base import StoreAdapter
from ..models import DealItem, StoreType
from .. import config

_ENDPOINT = "https://openapi.naver.com/v1/search/shop.json"
_TAG_RE = re.compile(r"</?b>")


def _clean(title: str) -> str:
    """네이버가 제목에 넣는 <b> 태그와 HTML 엔티티를 정리한다."""
    return html.unescape(_TAG_RE.sub("", title)).strip()


class NaverShoppingAdapter(StoreAdapter):
    store_name = "네이버쇼핑"
    store_type = StoreType.ONLINE

    def fetch(self, context=None) -> List[DealItem]:
        if not config.has_naver():
            return []  # 검색 전용 소스 — 키 없으면 조용히 비활성
        try:
            import requests  # 지연 임포트

            keyword = getattr(context, "keyword", "") or ""
            keywords = [keyword] if keyword else config.WATCH_KEYWORDS
            items: List[DealItem] = []
            for kw in keywords:
                items.extend(self._search(requests, kw, display=5))
            return items
        except Exception as exc:
            print(f"[warn] 네이버 쇼핑 API 실패: {exc}")
            return []

    def _search(self, requests, keyword: str, display: int = 5) -> List[DealItem]:
        headers = {
            "X-Naver-Client-Id": config.NAVER_CLIENT_ID,
            "X-Naver-Client-Secret": config.NAVER_CLIENT_SECRET,
        }
        params = {"query": keyword, "display": display, "sort": "sim"}
        resp = requests.get(_ENDPOINT, headers=headers, params=params, timeout=10)
        resp.raise_for_status()
        out: List[DealItem] = []
        for it in resp.json().get("items", []):
            price = int(it.get("lprice", 0) or 0)
            if price <= 0:
                continue
            mall = it.get("mallName", "")
            category = it.get("category2") or it.get("category1") or "기타"
            out.append(
                DealItem(
                    store=self.store_name,
                    store_type=self.store_type,
                    name=_clean(it.get("title", "")),
                    sale_price=price,
                    category=category,
                    url=it.get("link", ""),
                    thumbnail=it.get("image", ""),
                    always_show=True,  # 검색 결과는 항상 노출
                    source="네이버 검색API",
                    note=f"판매처: {mall} · 최저가" if mall else "최저가",
                )
            )
        return out
