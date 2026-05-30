"""여러 매장 어댑터를 한 번에 모아서, 검색/필터/정렬해 주는 핵심 모듈.

핵심 규칙(사용자 요구사항):
  - 오프라인 매장: '그날의 할인 품목'을 그대로 보여준다.
  - 온라인 매장: 할인이 너무 많으니, '오늘 특가'이거나 '평소보다 확 싸진'
    품목만 골라서 보여준다.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional

from .adapters import ALL_ADAPTERS
from .models import DealItem, StoreType

# 온라인에서 '급락 특가'로 인정할 최소 하락율(%). 이 값 이상 싸졌거나
# 한정 특가(is_flash_deal)면 보여준다.
ONLINE_DROP_THRESHOLD = 25


@dataclass
class Filters:
    """검색 화면에서 넘어오는 조건."""

    keyword: str = ""          # 상품명 검색어
    store: str = ""            # 특정 매장만 (예: "이마트")
    category: str = ""         # 분류 필터
    store_type: str = ""       # "offline" / "online" / "" (전체)
    online_specials_only: bool = True  # 온라인은 특가만 (기본 켜짐)


@dataclass
class FetchContext:
    """어댑터 수집 시 전달되는 호출 맥락. 공식 API 어댑터가 검색에 사용한다."""

    keyword: str = ""


def collect_all(context: Optional[FetchContext] = None) -> List[DealItem]:
    """등록된 모든 어댑터에서 할인 품목을 수집한다.

    한 매장 수집이 실패해도 나머지는 계속되도록 매장별로 예외를 격리한다.
    """
    items: List[DealItem] = []
    for adapter_cls in ALL_ADAPTERS:
        adapter = adapter_cls()
        try:
            items.extend(adapter.fetch(context))
        except Exception as exc:  # 한 매장 장애가 전체를 막지 않도록
            print(f"[warn] {adapter.store_name} 수집 실패: {exc}")
    return items


def _is_online_special(item: DealItem) -> bool:
    """온라인 품목 중 '오늘 특가/급락' 또는 검색결과만 통과시킨다."""
    if item.always_show or item.is_flash_deal:
        return True
    drop = item.drop_rate
    return drop is not None and drop >= ONLINE_DROP_THRESHOLD


def apply_filters(items: List[DealItem], f: Filters) -> List[DealItem]:
    """필터 조건을 적용하고 보기 좋게 정렬한다."""
    result: List[DealItem] = []
    for item in items:
        # 온라인은 기본적으로 특가만 노출
        if (
            f.online_specials_only
            and item.store_type == StoreType.ONLINE
            and not _is_online_special(item)
        ):
            continue
        if f.store and item.store != f.store:
            continue
        if f.store_type and item.store_type.value != f.store_type:
            continue
        if f.category and item.category != f.category:
            continue
        if f.keyword and f.keyword.lower() not in item.name.lower():
            continue
        result.append(item)

    # 정렬: 할인율(또는 급락율) 큰 순 → 이름 순
    def sort_key(it: DealItem):
        rate = it.discount_rate if it.discount_rate is not None else (it.drop_rate or 0)
        return (-rate, it.name)

    result.sort(key=sort_key)
    return result


def search(filters: Optional[Filters] = None) -> List[DealItem]:
    """수집 + 필터를 한 번에. 화면/CLI에서 이 함수만 부르면 된다."""
    filters = filters or Filters()
    items = collect_all(FetchContext(keyword=filters.keyword))
    return apply_filters(items, filters)


def list_categories(items: List[DealItem]) -> List[str]:
    """현재 데이터에 존재하는 분류 목록(정렬)."""
    return sorted({it.category for it in items if it.category})


def list_stores(items: List[DealItem]) -> List[str]:
    """현재 데이터에 존재하는 매장 목록."""
    seen: list[str] = []
    for it in items:
        if it.store not in seen:
            seen.append(it.store)
    return seen
