"""장보기 웹앱 (Flask).

브라우저에서 오늘의 마트 할인 품목을 한눈에 본다.
실행:  python app.py   →  http://127.0.0.1:5000
"""

from __future__ import annotations

from flask import Flask, jsonify, render_template, request

from jangbogi.aggregator import (
    Filters,
    FetchContext,
    apply_filters,
    collect_all,
    list_categories,
    list_stores,
)
from jangbogi.models import StoreType

app = Flask(__name__)


def _read_filters() -> Filters:
    """쿼리스트링에서 필터 조건을 읽는다."""
    return Filters(
        keyword=request.args.get("q", "").strip(),
        store=request.args.get("store", "").strip(),
        category=request.args.get("category", "").strip(),
        store_type=request.args.get("type", "").strip(),
        # 체크박스: 'all=1'이면 온라인 전체(특가 외 포함)도 보여줌
        online_specials_only=request.args.get("all") != "1",
    )


@app.route("/")
def index():
    filters = _read_filters()
    all_items = collect_all(FetchContext(keyword=filters.keyword))
    items = apply_filters(all_items, filters)

    offline = [it for it in items if it.store_type == StoreType.OFFLINE]
    online = [it for it in items if it.store_type == StoreType.ONLINE]

    return render_template(
        "index.html",
        offline=offline,
        online=online,
        total=len(items),
        filters=filters,
        stores=list_stores(all_items),
        categories=list_categories(all_items),
        show_all_online=not filters.online_specials_only,
    )


@app.route("/api/deals")
def api_deals():
    """JSON API. 같은 필터 파라미터를 그대로 받는다."""
    filters = _read_filters()
    items = apply_filters(
        collect_all(FetchContext(keyword=filters.keyword)), filters
    )
    return jsonify({"count": len(items), "deals": [it.to_dict() for it in items]})


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
