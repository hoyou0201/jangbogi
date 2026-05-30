"""장보기 CLI (옵션).

웹앱 없이 터미널에서 바로 오늘의 할인을 보고 싶을 때 사용한다.
예)
  python cli.py                      # 전체 (온라인은 특가만)
  python cli.py --store 이마트        # 이마트만
  python cli.py --q 삼겹살            # 상품명 검색
  python cli.py --all                # 온라인 전체 포함
"""

from __future__ import annotations

import argparse

from jangbogi.aggregator import Filters, search
from jangbogi.models import StoreType


def main() -> None:
    p = argparse.ArgumentParser(description="오늘의 마트 할인 품목")
    p.add_argument("--q", default="", help="상품명 검색어")
    p.add_argument("--store", default="", help="특정 매장만 (예: 이마트)")
    p.add_argument("--category", default="", help="분류 필터")
    p.add_argument("--type", dest="store_type", default="",
                   choices=["", "offline", "online"], help="매장 유형")
    p.add_argument("--all", action="store_true", help="온라인 전체 포함(특가 외)")
    args = p.parse_args()

    items = search(Filters(
        keyword=args.q, store=args.store, category=args.category,
        store_type=args.store_type, online_specials_only=not args.all,
    ))

    if not items:
        print("조건에 맞는 할인 품목이 없습니다.")
        return

    print(f"\n🛒 오늘의 할인 {len(items)}건\n" + "=" * 56)
    last_type = None
    for it in items:
        if it.store_type != last_type:
            label = "🏬 오프라인" if it.store_type == StoreType.OFFLINE else "💻 온라인 특가"
            print(f"\n[{label}]")
            last_type = it.store_type
        rate = it.discount_rate
        rate_str = f"-{rate}%" if rate is not None else (
            f"↓{it.drop_rate}%" if it.drop_rate is not None else "")
        flash = " ⚡오늘특가" if it.is_flash_deal else ""
        orig = f" (정상 {it.original_price:,}원)" if it.original_price else ""
        print(f"  · [{it.store}] {it.name} — {it.sale_price:,}원 {rate_str}{orig}{flash}")
    print()


if __name__ == "__main__":
    main()
