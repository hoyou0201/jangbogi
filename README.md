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

## 공식 API 연동 (합법적 실데이터)

무단 크롤링 대신 **공식 API**를 사용합니다. 키가 없으면 자동으로 데모 샘플로
폴백하므로, 키 없이도 앱은 그대로 돕니다.

| 매장 | 공식 API | 어댑터 | 상태 |
|------|----------|--------|------|
| 쿠팡 | 쿠팡 파트너스 Open API (골드박스=오늘의특가) | `adapters/coupang.py` | ✅ 키 필요 |
| 네이버쇼핑 | 네이버 검색 API(쇼핑) — 가격검색 | `adapters/naver.py` | ✅ 키 필요 |
| 11번가 | 11번가 오픈 API (상품검색) | `adapters/elevenst.py` | ✅ 키 필요 |
| G마켓 | 공개 상품 API 없음(제휴 피드 필요) | `adapters/online.py` | ⚠️ 샘플 |
| 이마트·홈플러스·코스트코·트레이더스 | 공개 API 없음 | `adapters/offline.py` | ⚠️ 샘플/수동 |

### API 키 설정

```bash
cp .env.example .env   # 그리고 값 채우기
```

- 네이버: https://developers.naver.com/apps (애플리케이션 등록 → '검색' 사용)
- 쿠팡 파트너스: https://partners.coupang.com (Open API 키)
- 11번가: https://openapi.11st.co.kr

키를 채우면:
- **쿠팡** = 골드박스(오늘의 특가)가 `⚡오늘특가`로 자동 표시, 검색어 입력 시 상품 검색
- **네이버/11번가** = 검색어(또는 `WATCH_KEYWORDS`)로 최저가/할인 상품을 가져옴

> 쿠팡 파트너스 골드박스가 사용자가 원한 "오늘 갑자기 싸진 특가" 피드에 해당합니다.

### 오프라인 매장은?

이마트·홈플러스·코스트코·트레이더스는 공개 API가 없습니다. 무단 크롤링은
이용약관·저작권(DB권)·부정경쟁방지법 등 리스크가 있어 권장하지 않습니다.
대신 **직접 매장에서 확인한 가격을 수동 입력**하는 방식이 합법적이고 안전합니다
(가격은 '사실'이라 저작권 대상이 아님 — 단, 전단 이미지/로고 복제는 금지).
각 어댑터의 `fetch_raw()`를 구현하거나 `sample_deals.json`을 채우면 됩니다.

## 프로젝트 구조

```
app.py                         # Flask 웹앱
cli.py                         # 터미널용 CLI
.env.example                   # 공식 API 키 설정 예시
jangbogi/
  config.py                    # 공식 API 키/설정 (.env 로드)
  models.py                    # DealItem 등 공통 모델
  aggregator.py                # 수집 + 필터/정렬 (온라인 특가 규칙)
  adapters/
    base.py                    # StoreAdapter 뼈대
    offline.py                 # 이마트/홈플러스/코스트코/트레이더스 (샘플)
    online.py                  # G마켓 (샘플, 공식 API 없음)
    coupang.py                 # 쿠팡 파트너스 Open API
    naver.py                   # 네이버 검색API(쇼핑)
    elevenst.py                # 11번가 오픈API
  data/sample_deals.json       # 데모/폴백 샘플 데이터
templates/index.html
static/style.css
```
