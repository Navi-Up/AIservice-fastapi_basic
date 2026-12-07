# =====================================================================
#  [비동기 02] FastAPI 비동기 엔드포인트 — 마이페이지 API  (학생용)
# =====================================================================
#  🎯 목표
#    - async def 엔드포인트 안에서 await 로 "DB 조회"를 기다린다 (교재 예제).
#    - 독립적인 조회 3개를  순차 await  vs  asyncio.gather 로 비교한다.
#
#  📌 시나리오 : 마이페이지 = 회원 정보 + 주문 목록 + 포인트  (각각 DB 조회 1초)
#
#  📚 작업 순서 : TODO 1 → 6
#  ▶ 실행 : uvicorn main:app --reload
#  ✅ 채점 : pytest -v     (8개 모두 PASSED)
#  ✅ Postman : GET /mypage/1/sequential → elapsed 약 3초 · GET /mypage/1 → elapsed 약 1초
# =====================================================================
import asyncio
import time

from fastapi import FastAPI, HTTPException

app = FastAPI(title="비동기 02 - FastAPI async")

FETCH_DELAY = 2.0   # 교재 예제의 fetch_data 대기 시간(초)
DB_DELAY = 1.0      # DB 조회 1번에 걸리는 시간(초)   ※ 테스트는 0.2초로 줄여서 채점

FAKE_USERS = {
    1: {"id": 1, "name": "alice", "grade": "VIP"},
    2: {"id": 2, "name": "bob", "grade": "BASIC"},
}
FAKE_ORDERS = {
    1: [{"order_id": 101, "item": "키보드", "price": 59000},
        {"order_id": 102, "item": "마우스", "price": 29000}],
    2: [],
}
FAKE_POINTS = {1: 1200, 2: 0}


# ---------------------------------------------------------------------
# [1] 교재 예제
# ---------------------------------------------------------------------
async def fetch_data():
    # TODO 1: FETCH_DELAY 초 동안 비동기 대기 후 {"data": "some_data"} 반환
    pass


@app.get("/")
async def read_root():
    # TODO 2: data = await fetch_data()
    #         → {"message": "Hello, World!", "fetched_data": data} 반환
    pass


# ---------------------------------------------------------------------
# [2] 비동기 "DB 조회" 함수 3개
# ---------------------------------------------------------------------
async def get_user(user_id: int) -> dict | None:
    # TODO 3: DB_DELAY 초 비동기 대기 → FAKE_USERS.get(user_id) 반환
    pass


async def get_orders(user_id: int) -> list[dict]:
    """(완성본 제공) TODO 3 과 같은 모양"""
    await asyncio.sleep(DB_DELAY)
    return FAKE_ORDERS.get(user_id, [])


async def get_points(user_id: int) -> int:
    """(완성본 제공)"""
    await asyncio.sleep(DB_DELAY)
    return FAKE_POINTS.get(user_id, 0)


# ---------------------------------------------------------------------
# [3] 순차 await — 약 3초
# ---------------------------------------------------------------------
@app.get("/mypage/{user_id}/sequential")
async def mypage_sequential(user_id: int):
    start = time.perf_counter()
    # TODO 4:
    #   ① user = await get_user(user_id)
    #   ② user 가 None 이면 → HTTPException(404, "User not found")
    #   ③ orders = await get_orders(user_id)
    #   ④ points = await get_points(user_id)
    #   ⑤ return {"user": user, "orders": orders, "points": points,
    #             "elapsed": round(time.perf_counter() - start, 2)}
    pass


# ---------------------------------------------------------------------
# [4] asyncio.gather — 약 1초
# ---------------------------------------------------------------------
@app.get("/mypage/{user_id}")
async def mypage(user_id: int):
    start = time.perf_counter()
    # TODO 5:
    #   ① user, orders, points = await asyncio.gather(get_user(...), get_orders(...), get_points(...))
    #   ② user 가 None 이면 → 404 "User not found"
    #   ③ TODO 4 와 같은 모양으로 반환 (elapsed 포함)
    pass


# ---------------------------------------------------------------------
# TODO 6: Postman 으로 두 엔드포인트의 elapsed 를 비교하고 아래에 적어 보세요
#   GET /mypage/1/sequential → elapsed = ____ 초
#   GET /mypage/1            → elapsed = ____ 초
#
# 🤔 생각해 보기
#   1) /mypage/99 는 두 방식 중 어느 쪽이 더 빨리 404 를 줄까? 왜?
#   2) "회원 → 그 회원의 팀 → 팀 공지" 처럼 앞 결과가 필요한 조회도 gather 로 할 수 있을까?
# ---------------------------------------------------------------------
