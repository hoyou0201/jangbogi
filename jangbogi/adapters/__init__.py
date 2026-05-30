"""매장 어댑터 모음.

`ALL_ADAPTERS`에 등록된 어댑터들이 aggregator에 의해 일괄 수집된다.
새 매장을 추가하려면 어댑터를 만들고 여기 리스트에 추가하면 끝.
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
from .online import CoupangAdapter, GmarketAdapter

ALL_ADAPTERS: List[Type[StoreAdapter]] = [
    # 오프라인
    EmartAdapter,
    HomeplusAdapter,
    CostcoAdapter,
    TradersAdapter,
    # 온라인
    CoupangAdapter,
    GmarketAdapter,
]

__all__ = ["StoreAdapter", "ALL_ADAPTERS"]
