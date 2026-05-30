"""온라인 매장 어댑터 중 '공식 API가 없는' 곳.

쿠팡/네이버쇼핑/11번가는 각자 공식 API 어댑터(coupang.py / naver.py / elevenst.py)로
분리했다. 여기에는 공개 상품 API가 없어 샘플/수동 데이터로만 다루는 곳을 둔다.

- G마켓: 공개 상품 딜 API가 없다(제휴 피드 필요). 데모용 샘플 데이터 사용.
"""

from __future__ import annotations

from .base import StoreAdapter
from ..models import StoreType


class GmarketAdapter(StoreAdapter):
    store_name = "G마켓"
    store_type = StoreType.ONLINE
