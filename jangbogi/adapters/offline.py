"""오프라인 매장 어댑터: 이마트 / 홈플러스 / 코스트코 / 이마트 트레이더스.

각 매장은 '오늘의 할인 전단(행사 상품)'을 그대로 보여준다.
실제 수집을 붙이는 자리:
  - 이마트:   https://emart.ssg.com 행사/전단 페이지
  - 홈플러스: https://www.homeplus.co.kr 오늘의 행사
  - 코스트코: https://www.costco.co.kr 멤버십 특가/쿠폰
  - 트레이더스: https://traders.ssg.com 행사 상품
지금은 base의 샘플 데이터 로딩을 그대로 사용한다.
"""

from __future__ import annotations

from .base import StoreAdapter
from ..models import StoreType


class EmartAdapter(StoreAdapter):
    store_name = "이마트"
    store_type = StoreType.OFFLINE


class HomeplusAdapter(StoreAdapter):
    store_name = "홈플러스"
    store_type = StoreType.OFFLINE


class CostcoAdapter(StoreAdapter):
    store_name = "코스트코"
    store_type = StoreType.OFFLINE


class TradersAdapter(StoreAdapter):
    store_name = "이마트 트레이더스"
    store_type = StoreType.OFFLINE
