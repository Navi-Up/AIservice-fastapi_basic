# =====================================================================
#  [비동기 04] 실무 — 외부 API 여러 개를 동시에 호출하기  (학생용)
# =====================================================================
#  🎯 목표
#    - httpx.AsyncClient 로 외부 API 를 await 로 호출한다.
#    - asyncio.gather 로 3개 서비스를 동시에 호출한다.
#    - asyncio.wait_for 로 타임아웃을 건다.
#    - return_exceptions=True 로 "일부 실패해도 나머지는 보여 주는" 응답을 만든다.
#
#  📌 시나리오 : 주문 상세 = 주문(우리 DB) + 회원 서비스 + 상품 서비스 + 배송 서비스
#
#  📚 작업 순서 : TODO 1 → 4
#  ▶ 실행 (터미널 2개)
#     터미널 1) uvicorn services:app --port 8001     ← 외부 서비스 흉내 (완성본 제공)
#     터미널 2) uvicorn main:app --reload
#  ✅ 채점 : pytest -v     (9개 모두 PASSED) — 서버를 띄우지 않아도 채점됨
# =====================================================================
import asyncio
import os
import time
from contextlib import asynccontextmanager

import httpx
from fastapi import Depends, FastAPI, HTTPException, Request

SERVICE_URL = os.environ.get("SERVICE_URL", "http://127.0.0.1:8001")
SERVICE_TIMEOUT = 1.0   # 외부 호출 1건의 최대 대기 시간(초)

ORDERS = {
    1: {"order_id": 1, "user_id": 1, "product_id": 10},
    2: {"order_id": 2, "user_id": 2, "product_id": 20},
    999: {"order_id": 999, "user_id": 1, "product_id": 20},     # 배송 서비스가 응답 안 함
    500: {"order_id": 500, "user_id": 2, "product_id": 10},     # 배송 서비스가 503 에러
}


# ---------------------------------------------------------------------
# (완성본 제공) AsyncClient 를 앱 수명 동안 1개만 만들어 재사용
# ---------------------------------------------------------------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.client = httpx.AsyncClient(base_url=SERVICE_URL, timeout=SERVICE_TIMEOUT)
    yield
    await app.state.client.aclose()


app = FastAPI(title="비동기 04 - 외부 API 동시 호출", lifespan=lifespan)


def get_client(request: Request) -> httpx.AsyncClient:
    """(완성본 제공) 테스트에서는 가짜 클라이언트로 바꿔 끼움"""
    return request.app.state.client


def find_order(order_id: int) -> dict:
    """(완성본 제공)"""
    order = ORDERS.get(order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


async def fetch_json(client: httpx.AsyncClient, path: str) -> dict:
    # TODO 1: 외부 API 1건 호출
    #   ① resp = await asyncio.wait_for(client.get(path), timeout=SERVICE_TIMEOUT)
    #        → SERVICE_TIMEOUT 초 안에 안 끝나면 asyncio.TimeoutError
    #   ② resp.raise_for_status()      → 4xx/5xx 면 httpx.HTTPStatusError
    #   ③ return resp.json()
    pass


@app.get("/orders/{order_id}/sequential")
async def order_detail_sequential(order_id: int, client: httpx.AsyncClient = Depends(get_client)):
    start = time.perf_counter()
    order = find_order(order_id)
    # TODO 2: 순차 호출 (약 1.5초)
    #   user     = await fetch_json(client, f"/users/{order['user_id']}")
    #   product  = await fetch_json(client, f"/products/{order['product_id']}")
    #   shipping = await fetch_json(client, f"/shipping/{order_id}")
    #   return {"order_id", "user", "product", "shipping", "elapsed": round(..., 2)}
    pass


@app.get("/orders/{order_id}")
async def order_detail(order_id: int, client: httpx.AsyncClient = Depends(get_client)):
    start = time.perf_counter()
    order = find_order(order_id)
    # TODO 3: 동시 호출 (약 0.5초) — 하나라도 실패하면 전체 실패
    #   ① try:  user, product, shipping = await asyncio.gather(fetch_json(...), fetch_json(...), fetch_json(...))
    #   ② except (asyncio.TimeoutError, httpx.TimeoutException): → HTTPException(504, "Upstream timeout")
    #   ③ except httpx.HTTPError:                                → HTTPException(502, "Upstream error")
    #   ④ TODO 2 와 같은 모양으로 반환
    #   ※ except 순서 주의: 타임아웃을 먼저 잡아야 함 (httpx.TimeoutException 도 HTTPError 의 자식)
    pass


def describe_error(exc: BaseException) -> str:
    """(완성본 제공) 예외 → 짧은 설명"""
    if isinstance(exc, (asyncio.TimeoutError, httpx.TimeoutException)):
        return "timeout"
    if isinstance(exc, httpx.HTTPStatusError):
        return f"HTTP {exc.response.status_code}"
    if isinstance(exc, httpx.RequestError):
        return "connection error"
    return type(exc).__name__


@app.get("/orders/{order_id}/safe")
async def order_detail_safe(order_id: int, client: httpx.AsyncClient = Depends(get_client)):
    start = time.perf_counter()
    order = find_order(order_id)
    names = ("user", "product", "shipping")
    # TODO 4: 부분 실패 허용
    #   ① results = await asyncio.gather(fetch_json(...) 3개, return_exceptions=True)
    #   ② body = {"order_id": order_id},  errors = {}
    #   ③ for name, result in zip(names, results):
    #        result 가 예외(isinstance(result, BaseException))면 body[name] = None, errors[name] = describe_error(result)
    #        아니면 body[name] = result
    #   ④ body["errors"] = errors,  body["elapsed"] = round(..., 2)  → return body
    pass

# ---------------------------------------------------------------------
# 🤔 생각해 보기
#   1) services 서버를 끄고 GET /orders/1 과 /orders/1/safe 를 보내면 각각 어떻게 될까?
#   2) /orders/999 는 왜 3초가 아니라 약 1초 만에 504 가 올까?
#   3) 요청마다 httpx.AsyncClient() 를 새로 만들면 무엇이 손해일까?
#   4) async def 안에서 requests.get() 을 쓰면 안 되는 이유는? (03 단계 /blocking 과 비교)
# ---------------------------------------------------------------------
