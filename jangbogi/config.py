"""공식 API 자격증명/설정.

키는 코드에 박지 않고 환경변수로 받는다. `.env` 파일이 있으면 자동 로드한다.
(.env.example 참고)

발급처:
  - 네이버 검색 API:  https://developers.naver.com/apps  (검색 > 쇼핑)
  - 쿠팡 파트너스:    https://partners.coupang.com  (Open API 키)
  - 11번가 오픈API:   https://openapi.11st.co.kr
"""

from __future__ import annotations

import os

# .env 파일이 있으면 로드 (python-dotenv는 선택 의존성)
try:  # pragma: no cover
    from dotenv import load_dotenv

    load_dotenv()
except Exception:
    pass


# --- 네이버 검색(쇼핑) API ---
NAVER_CLIENT_ID = os.getenv("NAVER_CLIENT_ID", "")
NAVER_CLIENT_SECRET = os.getenv("NAVER_CLIENT_SECRET", "")

# --- 쿠팡 파트너스 Open API ---
COUPANG_ACCESS_KEY = os.getenv("COUPANG_ACCESS_KEY", "")
COUPANG_SECRET_KEY = os.getenv("COUPANG_SECRET_KEY", "")

# --- 11번가 오픈 API ---
ELEVENST_API_KEY = os.getenv("ELEVENST_API_KEY", "")

# 네이버/쿠팡 '딜 피드'로 기본 조회할 관심 키워드 (검색어가 없을 때 사용)
WATCH_KEYWORDS = [
    k.strip()
    for k in os.getenv("WATCH_KEYWORDS", "삼겹살,생수,라면,커피,화장지").split(",")
    if k.strip()
]


def has_naver() -> bool:
    return bool(NAVER_CLIENT_ID and NAVER_CLIENT_SECRET)


def has_coupang() -> bool:
    return bool(COUPANG_ACCESS_KEY and COUPANG_SECRET_KEY)


def has_elevenst() -> bool:
    return bool(ELEVENST_API_KEY)
