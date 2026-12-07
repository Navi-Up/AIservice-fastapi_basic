# =====================================================================
#  [비동기 04] 가짜 "외부 서비스" 서버 — 회원 · 상품 · 배송  (완성본 제공)
# =====================================================================
#  실무에서는 다른 팀/회사의 API 서버입니다. 여기서는 포트 8001 에 직접 띄웁니다.
#
#  ▶ 실행 : uvicorn services:app --port 8001
#
#  응답마다 SERVICE_DELAY 초가 걸립니다 (네트워크 + 상대 서버 처리 시간 흉내).
#  장애 상황도 흉내 냅니다.
#    GET /shipping/999 → SLOW_DELAY 초 동안 응답 없음 (타임아웃 장애)
#    GET /shipping/500 → 503 Service Unavailable  (서버 장애)
# =====================================================================
import asyncio

from fastapi import FastAPI, HTTPException

app = FastAPI(title="외부 서비스 (회원 · 상품 · 배송)")

SERVICE_DELAY = 0.5     # 정상 응답에 걸리는 시간(초)
SLOW_DELAY = 3.0        # 장애 흉내: 응답이 늦어지는 시간(초)

USERS = {1: {"id": 1, "name": "alice", "grade": "VIP"},
         2: {"id": 2, "name": "bob", "grade": "BASIC"}}
PRODUCTS = {10: {"id": 10, "name": "기계식 키보드", "price": 89000},
            20: {"id": 20, "name": "무선 마우스", "price": 39000}}


@app.get("/users/{user_id}")
async def get_user(user_id: int):
    await asyncio.sleep(SERVICE_DELAY)
    if user_id not in USERS:
        raise HTTPException(status_code=404, detail="User not found")
    return USERS[user_id]


@app.get("/products/{product_id}")
async def get_product(product_id: int):
    await asyncio.sleep(SERVICE_DELAY)
    if product_id not in PRODUCTS:
        raise HTTPException(status_code=404, detail="Product not found")
    return PRODUCTS[product_id]


@app.get("/shipping/{order_id}")
async def get_shipping(order_id: int):
    if order_id == 999:                         # 타임아웃 장애
        await asyncio.sleep(SLOW_DELAY)
    else:
        await asyncio.sleep(SERVICE_DELAY)
    if order_id == 500:                         # 서버 장애
        raise HTTPException(status_code=503, detail="Shipping service down")
    return {"order_id": order_id, "status": "배송중", "carrier": "CJ대한통운"}
