# =====================================================================
#  [비동기 03] def vs async def — FastAPI 는 어떻게 실행할까?  (학생용)
# =====================================================================
#  🎯 목표
#    - 교재의 /sync, /async 성능 비교를 직접 측정한다.
#    - async def 안에서 블로킹 함수(time.sleep)를 쓰면 서버 전체가 멈추는 것을 확인한다.
#    - run_in_threadpool 로 블로킹 함수를 안전하게 호출한다.
#
#  📌 FastAPI 실행 규칙
#     def 엔드포인트       → 쓰레드풀(기본 40개)의 작업 쓰레드에서 실행
#     async def 엔드포인트 → 메인 쓰레드의 이벤트 루프에서 실행 (블로킹 금지!)
#
#  📚 작업 순서 : TODO 1 → 5
#  ▶ 실행 : uvicorn main:app           (측정할 때는 --reload 없이)
#  ▶ 측정 : 다른 터미널에서  python client_compare.py  /  python bench.py
#  ✅ 채점 : pytest -v     (7개 모두 PASSED)
# =====================================================================
import asyncio
import threading
import time

from fastapi import FastAPI
from fastapi.concurrency import run_in_threadpool

app = FastAPI(title="비동기 03 - def vs async def")

SLEEP = 1.0     # "외부 작업" 1번에 걸리는 시간(초)   ※ 테스트는 0.2초로 줄여서 채점


def info(kind: str, start: float) -> dict:
    """응답 공통 형식 — 어떤 쓰레드에서 실행됐는지도 함께 (완성본 제공)"""
    return {
        "type": kind,
        "elapsed_time": round(time.perf_counter() - start, 3),
        "thread": threading.current_thread().name,
    }


# TODO 1: [동기 처리 · 교재] GET /sync
#   - 일반 def 함수 read_sync_item()
#   - start = time.perf_counter() → time.sleep(SLEEP) → return info("sync", start)


# TODO 2: [비동기 처리 · 교재] GET /async
#   - async def read_async_item()
#   - start 기록 → await asyncio.sleep(SLEEP) → return info("async", start)


# TODO 3: [❌ 흔한 실수] GET /blocking
#   - async def read_blocking_item()
#   - start 기록 → time.sleep(SLEEP)  (await 없이!) → return info("blocking", start)


# TODO 4: [✅ 해결] GET /fixed
#   - async def read_fixed_item()
#   - start 기록 → await run_in_threadpool(time.sleep, SLEEP) → return info("fixed", start)
#     (참고: 표준 라이브러리 방식은 await asyncio.to_thread(time.sleep, SLEEP))


# ---------------------------------------------------------------------
# TODO 5: 서버를 켜고 python bench.py 를 실행해 표를 채워 보세요
#
#   엔드포인트   thread            순차 10개   동시 10개   동시 50개
#   /sync       ____________      ____초      ____초      ____초
#   /async      ____________      ____초      ____초      ____초
#   /blocking   ____________      ____초      ____초      ____초
#   /fixed      ____________      ____초      ____초      ____초
#
# 🤔 생각해 보기
#   1) 교재는 "비동기 1초, 동기 10초"라고 했다. 그런데 /sync 를 "동시에" 10개 보내면?
#      → 교재 비교에서 실제로 달랐던 것은 엔드포인트일까, 클라이언트일까?
#   2) /sync 를 동시에 50개 보내면 왜 약 2초일까? (힌트: 쓰레드풀 40개)
#   3) /blocking 이 실행되는 동안 다른 사람의 /async 요청은 어떻게 될까?
#   4) async def 안에서 requests.get() 을 쓰면 어떤 문제가 생길까?
# ---------------------------------------------------------------------
