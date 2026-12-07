# =====================================================================
#  [비동기 05] 자동 채점 — pytest -v
#  services.py 를 ASGITransport 로 연결합니다 (서버 실행 불필요).
#  "http://down" 으로 시작하는 주소는 연결 실패(error)를 흉내 냅니다.
# =====================================================================
import asyncio
import time

import httpx
import pytest

import main
import services

SVC = "http://services/health"


class RoutingTransport(httpx.AsyncBaseTransport):
    """host 가 services 면 가짜 서버로, down 이면 연결 실패"""
    def __init__(self):
        self.asgi = httpx.ASGITransport(app=services.app)

    async def handle_async_request(self, request):
        if request.url.host == "down":
            raise httpx.ConnectError("connection refused", request=request)
        return await self.asgi.handle_async_request(request)


@pytest.fixture(autouse=True)
def clear_overrides():
    yield
    main.app.dependency_overrides.clear()


def check(body: dict):
    async def run():
        svc = httpx.AsyncClient(transport=RoutingTransport())
        main.app.dependency_overrides[main.get_client] = lambda: svc
        async with svc, httpx.AsyncClient(transport=httpx.ASGITransport(app=main.app),
                                          base_url="http://test") as ac:
            start = time.perf_counter()
            r = await ac.post("/health-check", json=body)
            return r, time.perf_counter() - start
    return asyncio.run(run())


def urls(n: int, delay: float = 0.2) -> list[str]:
    return [f"{SVC}/s{i}?delay={delay}" for i in range(n)]


def test_all_up():
    r, _ = check({"urls": urls(3), "concurrency": 3})
    body = r.json()
    assert r.status_code == 200
    assert [x["status"] for x in body["results"]] == ["up"] * 3
    assert body["summary"] == {"up": 3, "down": 0, "timeout": 0, "error": 0}


def test_concurrent_is_fast():
    r, sec = check({"urls": urls(6), "concurrency": 6})
    assert r.status_code == 200 and r.json()["summary"]["up"] == 6
    assert sec < 0.5                                   # 6개 × 0.2초인데 약 0.2초


def test_semaphore_limits_concurrency():
    r, sec = check({"urls": urls(6), "concurrency": 2})
    assert r.status_code == 200
    assert sec >= 0.55                                 # 2개씩 3번 → 약 0.6초


def test_down_timeout_error_statuses():
    body = check({"urls": [f"{SVC}/api?delay=0.1",
                           f"{SVC}/db?delay=0.1&code=503",
                           f"{SVC}/legacy?delay=3",
                           "http://down/health/x"],
                  "timeout": 0.5, "concurrency": 4})[0].json()
    got = [(x["status"], x["code"]) for x in body["results"]]
    assert got == [("up", 200), ("down", 503), ("timeout", None), ("error", None)]
    assert body["summary"] == {"up": 1, "down": 1, "timeout": 1, "error": 1}


def test_timeout_does_not_wait_full_delay():
    r, sec = check({"urls": [f"{SVC}/legacy?delay=3"], "timeout": 0.3})
    assert r.json()["results"][0]["status"] == "timeout"
    assert sec < 1.0


def test_results_keep_request_order():
    body = check({"urls": [f"{SVC}/slow?delay=0.3", f"{SVC}/fast?delay=0.05"], "concurrency": 2})[0].json()
    assert [x["url"].split("/")[-1].split("?")[0] for x in body["results"]] == ["slow", "fast"]
    assert body["results"][0]["ms"] > body["results"][1]["ms"]


@pytest.mark.parametrize("bad", [
    {"urls": []},                                     # 1개 이상
    {"urls": ["http://x"], "concurrency": 0},          # 1 이상
    {"urls": ["http://x"], "timeout": 0},              # 0 초과
])
def test_validation_422(bad):
    assert check(bad)[0].status_code == 422
