"""쿠팡 어댑터 — 공식 '쿠팡 파트너스 Open API' 연동.

- 검색어가 없으면: 골드박스(/products/goldbox) = '오늘의 특가' 피드 → is_flash_deal=True
- 검색어가 있으면: 상품 검색(/products/search)
키(COUPANG_ACCESS_KEY/SECRET_KEY)가 없으면 데모용 샘플 데이터로 폴백한다.

API 문서: https://partners.coupang.com  (Open API)
인증: HMAC-SHA256 (CEA 서명)
"""

from __future__ import annotations

import hashlib
import hmac
import time
from typing import List

from .base import StoreAdapter
from ..models import DealItem, StoreType
from .. import config

_DOMAIN = "https://api-gateway.coupang.com"
_GOLDBOX = "/v2/providers/affiliate_open_api/apis/openapi/v1/products/goldbox"
_SEARCH = "/v2/providers/affiliate_open_api/apis/openapi/v1/products/search"


def _authorization(method: str, path: str, query: str) -> str:
    """쿠팡 HMAC(CEA) Authorization 헤더 값을 만든다."""
    signed_date = time.strftime("%y%m%dT%H%M%SZ", time.gmtime())
    message = signed_date + method + path + query
    signature = hmac.new(
        config.COUPANG_SECRET_KEY.encode("utf-8"),
        message.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
    return (
        "CEA algorithm=HmacSHA256, "
        f"access-key={config.COUPANG_ACCESS_KEY}, "
        f"signed-date={signed_date}, "
        f"signature={signature}"
    )


class CoupangPartnersAdapter(StoreAdapter):
    store_name = "쿠팡"
    store_type = StoreType.ONLINE

    def fetch(self, context=None) -> List[DealItem]:
        if not config.has_coupang():
            # 키 미설정 → 데모 데이터로 폴백
            return self.sample_items()
        try:
            import requests  # 지연 임포트 (선택 의존성)

            keyword = getattr(context, "keyword", "") or ""
            if keyword:
                return self._search(requests, keyword)
            return self._goldbox(requests)
        except Exception as exc:
            print(f"[warn] 쿠팡 파트너스 API 실패, 샘플로 폴백: {exc}")
            return self.sample_items()

    # ---- 실제 API 호출 -------------------------------------------------

    def _request(self, requests, path: str, query: str) -> dict:
        url = f"{_DOMAIN}{path}" + (f"?{query}" if query else "")
        headers = {"Authorization": _authorization("GET", path, query)}
        resp = requests.get(url, headers=headers, timeout=10)
        resp.raise_for_status()
        return resp.json()

    def _goldbox(self, requests) -> List[DealItem]:
        data = self._request(requests, _GOLDBOX, "").get("data", []) or []
        return [self._to_deal(d, flash=True) for d in data]

    def _search(self, requests, keyword: str) -> List[DealItem]:
        from urllib.parse import urlencode

        query = urlencode({"keyword": keyword, "limit": 20})
        body = self._request(requests, _SEARCH, query).get("data", {}) or {}
        products = body.get("productData", []) if isinstance(body, dict) else body
        return [self._to_deal(d, flash=False) for d in products]

    def _to_deal(self, d: dict, flash: bool) -> DealItem:
        note = []
        if d.get("isRocket"):
            note.append("로켓배송")
        if flash:
            note.append("골드박스 오늘의특가")
        return DealItem(
            store=self.store_name,
            store_type=self.store_type,
            name=d.get("productName", ""),
            sale_price=int(d.get("productPrice", 0) or 0),
            category=d.get("categoryName", "기타"),
            url=d.get("productUrl", ""),
            thumbnail=d.get("productImage", ""),
            is_flash_deal=flash,
            always_show=not flash,  # 검색 결과는 특가 필터 우회해 노출
            source="쿠팡 파트너스 API",
            note=" · ".join(note),
        )
