"""매장 어댑터 모음.

`ALL_ADAPTERS`에 등록된 어댑터들이 aggregator에 의해 일괄 수집된다.
새 매장을 추가하려면 어댑터를 만들고 여기 리스트에 추가하면 끝.

- 오프라인(이마트/홈플러스/코스트코/트레이더스): 공개 API 없음 → 샘플/수동 데이터
- 쿠팡/네이버쇼핑/11번가: 공식 API 어댑터 (키 없으면 데모/빈 결과로 폴백)
- G마켓: 공개 상품 API 없음 → 샘플 데이터
"""

from __future__ import annotations

from typing import List, Type

from .base import StoreAdapter
from .offline import (
    CostcoAdapter,
    EmartAdapter,
    HomeplusAdapter,
    TradersAdapter,
)
from .online import GmarketAdapter
from .coupang import CoupangPartnersAdapter
from .naver import NaverShoppingAdapter
from .elevenst import ElevenstAdapter

ALL_ADAPTERS: List[Type[StoreAdapter]] = [
    # 오프라인 (공개 API 없음 → 샘플/수동)
    EmartAdapter,
    HomeplusAdapter,
    CostcoAdapter,
    TradersAdapter,
    # 온라인 — 공식 API 연동
    CoupangPartnersAdapter,   # 쿠팡 파트너스 (골드박스=오늘의특가)
    NaverShoppingAdapter,     # 네이버 검색API (가격검색)
    ElevenstAdapter,          # 11번가 오픈API (상품검색)
    # 온라인 — 공식 API 없음 (샘플)
    GmarketAdapter,
]

__all__ = ["StoreAdapter", "ALL_ADAPTERS"]
