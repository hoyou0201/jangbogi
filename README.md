# 🛒 장보기 (jangbogi)

한국 마트의 **그날 할인 품목**을 한 곳에서 모아 보여주는 프로그램입니다.

- **오프라인 매장**: 이마트 · 홈플러스 · 코스트코 · 이마트 트레이더스 → 오늘의 할인(행사) 품목 전부
- **온라인 매장**: 쿠팡 · G마켓 → 할인이 너무 많으니 **오늘 특가 / 평소보다 확 싸진 것**만 골라서

## 빠르게 실행하기

```bash
pip install -r requirements.txt

# 웹앱
python app.py          # http://127.0.0.1:5000

# 터미널(CLI)
python cli.py                 # 전체 (온라인은 특가만)
python cli.py --store 이마트   # 특정 매장
python cli.py --q 삼겹살       # 상품명 검색
python cli.py --all           # 온라인 전체 포함
```

JSON API: `GET /api/deals` (웹앱과 동일한 필터 파라미터 사용)

## 어떻게 동작하나요

```
브라우저 / CLI
      │
      ▼
  aggregator  ──►  필터·정렬 (온라인은 '특가만' 규칙 적용)
      │
      ▼
  매장 어댑터들 (StoreAdapter)
   ├─ 이마트 / 홈플러스 / 코스트코 / 트레이더스   (오프라인)
   └─ 쿠팡 / G마켓                              (온라인)
      │
      ▼
  DealItem (공통 데이터 모델)
```

- **매장마다 어댑터를 분리**했습니다. 한 매장 사이트가 막히거나 구조가 바뀌어도
  나머지는 계속 동작합니다. (`collect_all()`이 매장별 예외를 격리)
- 화면/필터/정렬은 매장을 신경 쓰지 않습니다. 모두 공통 `DealItem`만 다룹니다.

## "온라인 특가"는 어떻게 골라내나요

`jangbogi/aggregator.py`의 규칙:

1. `is_flash_deal`(오늘만특가·타임특가·골드박스·슈퍼딜 등 한정 행사)이면 → **표시**
2. 평소 시세(`usual_price`) 대비 하락율이 `ONLINE_DROP_THRESHOLD`(기본 25%) 이상이면 → **표시**
3. 그 외 상시 할인은 숨김 (웹의 "온라인 전체 보기" 체크 또는 CLI `--all`로 해제 가능)

## 실제 데이터로 바꾸기 (중요)

지금은 **시연용 샘플 데이터**(`jangbogi/data/sample_deals.json`)로 동작합니다.
이마트·홈플러스·코스트코·쿠팡·G마켓 등은 **공개 할인 API가 없고**, 사이트
구조가 자주 바뀌며 봇 차단도 있어, "항상 자동으로 완벽히 긁어오는" 것은
현실적으로 어렵습니다. 그래서 수집을 매장별 어댑터로 분리해 두었습니다.

실데이터를 붙이려면 각 어댑터의 `fetch_raw()`만 구현하면 됩니다:

```python
# jangbogi/adapters/offline.py
class EmartAdapter(StoreAdapter):
    store_name = "이마트"
    store_type = StoreType.OFFLINE

    def fetch_raw(self) -> list[dict]:
        # 예: requests/BeautifulSoup 또는 Playwright로 행사 페이지 파싱
        # 반환 형식은 sample_deals.json의 한 항목과 동일한 dict 리스트
        ...
```

반환 dict 필드는 `jangbogi/data/sample_deals.json`을 그대로 따르면 됩니다.

> 참고: 실제 수집 시 각 사이트의 robots.txt와 이용약관을 확인하고,
> 요청 빈도를 적절히 제한하세요.

## 프로젝트 구조

```
app.py                         # Flask 웹앱
cli.py                         # 터미널용 CLI
jangbogi/
  models.py                    # DealItem 등 공통 모델
  aggregator.py                # 수집 + 필터/정렬 (온라인 특가 규칙)
  adapters/
    base.py                    # StoreAdapter 뼈대
    offline.py                 # 이마트/홈플러스/코스트코/트레이더스
    online.py                  # 쿠팡/G마켓
  data/sample_deals.json       # 시연용 샘플 데이터
templates/index.html
static/style.css
```
