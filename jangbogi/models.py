"""공통 데이터 모델.

모든 매장 어댑터는 매장이 어디든 상관없이 동일한 `DealItem` 형태로
할인 품목을 반환한다. 덕분에 화면/필터/정렬 로직은 매장을 신경 쓰지 않아도 된다.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from enum import Enum
from typing import Optional


class StoreType(str, Enum):
    """매장 유형. 오프라인과 온라인은 보여주는 규칙이 다르다."""

    OFFLINE = "offline"  # 이마트, 홈플러스, 코스트코, 트레이더스 ...
    ONLINE = "online"    # 쿠팡, G마켓 ...


@dataclass
class DealItem:
    """할인 품목 1건.

    가격 단위는 원(KRW). `original_price`가 없으면 할인율 계산은 생략된다.
    """

    store: str                       # 매장 이름 (예: "이마트")
    store_type: StoreType            # 오프라인 / 온라인
    name: str                        # 상품명
    sale_price: int                  # 할인가
    original_price: Optional[int] = None  # 정상가 (없을 수 있음)
    category: str = "기타"           # 분류 (식품/생활/가전 ...)
    unit: str = ""                   # 단위/용량 (예: "1.8L", "100g당")
    branch: str = ""                 # 오프라인 지점 (예: "성수점")
    url: str = ""                    # 상품/전단 링크
    thumbnail: str = ""              # 이미지 URL
    valid_date: Optional[date] = None  # 할인 적용 날짜
    # 온라인 전용: 평소가 대비 갑자기 떨어진 '특가' 여부와 근거
    is_flash_deal: bool = False      # 오늘만/타임특가 같은 한정 특가
    usual_price: Optional[int] = None  # 최근 평소 시세 (온라인 급락 판단용)
    note: str = ""                   # 비고 (예: "1인 2개 한정")
    always_show: bool = False        # 검색 결과 등 '특가 필터'를 우회해 항상 노출
    source: str = ""                 # 데이터 출처 (예: "쿠팡 파트너스 API")

    # ---- 계산 프로퍼티 -------------------------------------------------

    @property
    def discount_rate(self) -> Optional[int]:
        """정상가 대비 할인율(%). 정상가가 없으면 None."""
        if not self.original_price or self.original_price <= 0:
            return None
        rate = (1 - self.sale_price / self.original_price) * 100
        return round(rate)

    @property
    def drop_rate(self) -> Optional[int]:
        """온라인 '평소 시세' 대비 하락율(%). 갑자기 싸진 정도를 나타낸다."""
        base = self.usual_price or self.original_price
        if not base or base <= 0:
            return None
        return round((1 - self.sale_price / base) * 100)

    def to_dict(self) -> dict:
        """JSON 직렬화용 dict."""
        return {
            "store": self.store,
            "store_type": self.store_type.value,
            "name": self.name,
            "category": self.category,
            "unit": self.unit,
            "branch": self.branch,
            "sale_price": self.sale_price,
            "original_price": self.original_price,
            "usual_price": self.usual_price,
            "discount_rate": self.discount_rate,
            "drop_rate": self.drop_rate,
            "is_flash_deal": self.is_flash_deal,
            "url": self.url,
            "thumbnail": self.thumbnail,
            "valid_date": self.valid_date.isoformat() if self.valid_date else None,
            "note": self.note,
            "source": self.source,
        }
