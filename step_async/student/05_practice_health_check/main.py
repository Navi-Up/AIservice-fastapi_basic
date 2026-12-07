# =====================================================================
#  [비동기 05] 종합 실습 — 서비스 상태 점검(Health Check) API  (학생용)
# =====================================================================
#  🎯 목표 (01~04 종합 + 새 개념 Semaphore)
#    - URL 여러 개를 동시에 점검한다 (gather)
#    - 각 점검에 타임아웃을 건다 (wait_for)
#    - 하나가 실패해도 전체 응답은 200 — 결과에 상태를 담는다
#    - asyncio.Semaphore 로 "동시에 몇 개까지"를 제한한다
#
#  📚 작업 순서 : TODO 1 → 4
#  ▶ 실행 (터미널 2개)
#     터미널 1) uvicorn services:app --port 8001     ← 점검 대상 (완성본 제공)
#     터미널 2) uvicorn main:app --reload
#  ▶ 확인 : POST /health-check   (Body raw JSON)
#     {
#       "urls": ["http://127.0.0.1:8001/health/api?delay=0.3",
#                "http://127.0.0.1:8001/health/db?delay=0.3&code=503",
#                "http://127.0.0.1:8001/health/legacy?delay=5",
#                "http://127.0.0.1:9999/health/nowhere"],
#       "timeout": 1.0,
#       "concurrency": 2
#     }
#  ✅ 채점 : pytest -v     (9개 모두 PASSED)
# =====================================================================
import asyncio
import time
from contextlib import asynccontextmanager
from typing import Literal

import httpx
from fastapi import Depends, FastAPI, Request
from pydantic import BaseModel, Field


# ---------------------------------------------------------------------
# 요청 / 응답 모델 (완성본 제공)
# ---------------------------------------------------------------------
class CheckRequest(BaseModel):
    urls: list[str] = Field(min_length=1, max_length=50)
    timeout: float = Field(1.0, gt=0, le=10)
    concurrency: int = Field(5, ge=1, le=20)


class CheckResult(BaseModel):
    url: str
    status: Literal["up", "down", "timeout", "error"]
    code: int | None = None
    ms: int


class CheckResponse(BaseModel):
    results: list[CheckResult]
    summary: dict[str, int]
    elapsed: float


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.client = httpx.AsyncClient()
    yield
    await app.state.client.aclose()


app = FastAPI(title="비동기 05 - Health Check", lifespan=lifespan)


def get_client(request: Request) -> httpx.AsyncClient:
    return request.app.state.client


async def check_one(client: httpx.AsyncClient, url: str, timeout: float,
                    sem: asyncio.Semaphore) -> CheckResult:
    # TODO 1: URL 1개 점검
    #   async with sem:                              ← 빈자리가 날 때까지 기다렸다가 들어감
    #       start = time.perf_counter()
    #       try:
    #           resp = await asyncio.wait_for(client.get(url), timeout=timeout)
    #           status 는 resp.status_code < 400 이면 "up", 아니면 "down"  /  code = resp.status_code
    #       except (asyncio.TimeoutError, httpx.TimeoutException):  status, code = "timeout", None
    #       except httpx.RequestError:                              status, code = "error", None
    #       ms = int((time.perf_counter() - start) * 1000)
    #   return CheckResult(url=url, status=status, code=code, ms=ms)
    pass


async def check_all(client: httpx.AsyncClient, req: CheckRequest) -> list[CheckResult]:
    # TODO 2: 여러 URL 동시 점검
    #   ① sem = asyncio.Semaphore(req.concurrency)       ← 요청마다 새로 만들기
    #   ② req.urls 의 각 url 로 check_one(...) 코루틴을 만들어 asyncio.gather 로 실행
    #   ③ 결과를 list 로 return (요청한 urls 순서 그대로)
    pass


def summarize(results: list[CheckResult]) -> dict[str, int]:
    # TODO 3: {"up": 0, "down": 0, "timeout": 0, "error": 0} 에서 시작해 status 별 개수 세기
    pass


# TODO 4: POST /health-check  (response_model=CheckResponse)
#   async def health_check(req: CheckRequest, client: httpx.AsyncClient = Depends(get_client)):
#       start 기록 → results = await check_all(client, req)
#       → CheckResponse(results=..., summary=summarize(results), elapsed=round(..., 2)) 반환


# ---------------------------------------------------------------------
# 🤔 생각해 보기
#   1) URL 6개(각 0.3초)를 concurrency 2 로 점검하면 전체 몇 초? 6 으로 하면?
#   2) Semaphore 를 전역 변수로 1개만 만들면, 두 사람이 동시에 요청할 때 어떤 일이 생길까?
#   3) 1000개 URL 을 제한 없이 동시에 점검하면 상대 서버와 우리 서버에 어떤 문제가 생길까?
# ---------------------------------------------------------------------
