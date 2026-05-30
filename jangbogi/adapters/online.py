"""온라인 매장 어댑터: 쿠팡 / G마켓.

온라인은 상시 할인이 워낙 많기 때문에, 어댑터 단계에서 '특가성' 신호를
표준화해 둔다. 무엇을 '오늘 특가/급락'으로 볼지는 aggregator가 최종 판단하되,
어댑터는 다음 정보를 채워준다.
  - is_flash_deal: 타임특가/오늘만특가 같은 한정 행사 여부
  - usual_price:   최근 평소 시세 (급락 판단 기준)

실제 수집을 붙이는 자리:
  - 쿠팡:   골드박스/로켓특가 페이지, 카테고리 베스트의 가격 변동
  - G마켓:  슈퍼딜/오늘의 특가 페이지
지금은 base의 샘플 데이터 로딩을 그대로 사용한다.
"""

from __future__ import annotations

from .base import StoreAdapter
from ..models import StoreType


class CoupangAdapter(StoreAdapter):
    store_name = "쿠팡"
    store_type = StoreType.ONLINE


class GmarketAdapter(StoreAdapter):
    store_name = "G마켓"
    store_type = StoreType.ONLINE
