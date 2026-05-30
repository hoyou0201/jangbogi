"""매장 어댑터의 공통 뼈대.

새 매장을 추가하려면 `StoreAdapter`를 상속해서 `fetch_raw()`만 구현하면 된다.
실제 운영에서는 `fetch_raw()` 안에서 해당 매장 사이트/앱 API를 호출해
파싱하면 되고, 지금은 샘플 데이터(JSON)에서 자기 매장 몫만 읽어오는
기본 구현을 제공한다.

주의: 이마트/홈플러스/코스트코/쿠팡/G마켓 등은 공개 할인 API가 없고
사이트 구조가 자주 바뀌며 봇 차단도 있다. 그래서 '수집'은 매장마다
별도 어댑터로 분리해 두어, 한 곳이 막혀도 나머지는 동작하도록 설계했다.
"""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import List

from ..models import DealItem, StoreType

# 샘플 데이터 위치 (프로젝트 루트의 jangbogi/data/sample_deals.json)
_DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "sample_deals.json"


def _load_sample() -> list[dict]:
    if not _DATA_PATH.exists():
        return []
    with _DATA_PATH.open(encoding="utf-8") as f:
        return json.load(f)


class StoreAdapter:
    """모든 매장 어댑터의 부모 클래스."""

    #: 매장 표시 이름 (서브클래스에서 지정)
    store_name: str = ""
    #: 오프라인 / 온라인
    store_type: StoreType = StoreType.OFFLINE

    def fetch_raw(self) -> List[dict]:
        """매장에서 원시 할인 데이터를 가져온다.

        기본 구현은 샘플 JSON에서 자기 매장 항목만 골라 반환한다.
        실제 수집을 붙일 때는 이 메서드만 오버라이드하면 된다.
        """
        return [d for d in _load_sample() if d.get("store") == self.store_name]

    def fetch(self, context=None) -> List[DealItem]:
        """원시 데이터를 공통 `DealItem` 리스트로 변환한다.

        `context`는 검색어 등 호출 맥락(FetchContext). 샘플 어댑터는 무시하지만,
        공식 API 어댑터는 검색어 기반으로 조회할 때 사용한다.
        """
        return self.sample_items()

    def sample_items(self) -> List[DealItem]:
        """샘플 JSON에서 자기 매장 몫을 DealItem으로 돌려준다.

        공식 API 어댑터가 '키가 없을 때의 데모 폴백'으로도 재사용한다.
        """
        return [self._to_item(raw) for raw in self.fetch_raw()]

    # ---- 내부 변환 -----------------------------------------------------

    def _to_item(self, raw: dict) -> DealItem:
        vd = raw.get("valid_date")
        valid_date = date.fromisoformat(vd) if vd else None
        return DealItem(
            store=self.store_name,
            store_type=self.store_type,
            name=raw["name"],
            sale_price=int(raw["sale_price"]),
            original_price=raw.get("original_price"),
            category=raw.get("category", "기타"),
            unit=raw.get("unit", ""),
            branch=raw.get("branch", ""),
            url=raw.get("url", ""),
            thumbnail=raw.get("thumbnail", ""),
            valid_date=valid_date,
            is_flash_deal=bool(raw.get("is_flash_deal", False)),
            usual_price=raw.get("usual_price"),
            note=raw.get("note", ""),
        )
