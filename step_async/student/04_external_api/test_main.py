# =====================================================================
#  [비동기 04] 자동 채점 — pytest -v
#  - services.py 를 실제로 띄우지 않고, ASGITransport 로 메모리 안에서 연결합니다.
#  - 대기 시간: 정상 0.2초 · 느린 배송 2초 · 타임아웃 0.5초
# =====================================================================
import asyncio
import time

import httpx
import pytest

import main
import services

D, SLOW, TIMEOUT = 0.2, 2.0, 0.5


@pytest.fixture(autouse=True)
def fast(monkeypatch):
    monkeypatch.setattr(services, "SERVICE_DELAY", D)
    monkeypatch.setattr(services, "SLOW_DELAY", SLOW)
    monkeypatch.setattr(main, "SERVICE_TIMEOUT", TIMEOUT)
    yield
    main.app.dependency_overrides.clear()


def call(path: str):
    """우리 서버(main)에 요청 → 우리 서버는 가짜 외부 서비스(services)를 호출"""
    async def run():
        svc = httpx.AsyncClient(transport=httpx.ASGITransport(app=services.app), base_url="http://services")
        main.app.dependency_overrides[main.get_client] = lambda: svc
        async with svc, httpx.AsyncClient(transport=httpx.ASGITransport(app=main.app),
                                          base_url="http://test") as ac:
            start = time.perf_counter()
            r = await ac.get(path)
            return r, time.perf_counter() - start
    return asyncio.run(run())


def test_sequential_takes_sum():
    r, sec = call("/orders/1/sequential")
    assert r.status_code == 200
    assert r.json()["user"]["name"] == "alice"
    assert sec >= 3 * D * 0.95


def test_gather_takes_max():
    r, sec = call("/orders/1")
    body = r.json()
    assert r.status_code == 200
    assert body["product"]["name"] == "기계식 키보드" and body["shipping"]["status"] == "배송중"
    assert sec < 2 * D


def test_same_result():
    a = call("/orders/2/sequential")[0].json()
    b = call("/orders/2")[0].json()
    for key in ("user", "product", "shipping"):
        assert a[key] == b[key]


def test_order_not_found():
    r, _ = call("/orders/7")
    assert r.status_code == 404 and r.json() == {"detail": "Order not found"}


def test_timeout_returns_504_quickly():
    r, sec = call("/orders/999")
    assert r.status_code == 504 and r.json() == {"detail": "Upstream timeout"}
    assert sec < SLOW                         # 2초를 다 기다리지 않고 약 0.5초에 포기


def test_upstream_error_returns_502():
    r, _ = call("/orders/500")
    assert r.status_code == 502 and r.json() == {"detail": "Upstream error"}


def test_safe_partial_on_timeout():
    r, sec = call("/orders/999/safe")
    body = r.json()
    assert r.status_code == 200
    assert body["user"]["name"] == "alice" and body["product"]["name"] == "무선 마우스"
    assert body["shipping"] is None and body["errors"] == {"shipping": "timeout"}
    assert sec < SLOW


def test_safe_partial_on_error():
    body = call("/orders/500/safe")[0].json()
    assert body["shipping"] is None and body["errors"] == {"shipping": "HTTP 503"}
    assert body["user"]["name"] == "bob"


def test_safe_no_errors():
    body = call("/orders/1/safe")[0].json()
    assert body["errors"] == {} and body["shipping"]["order_id"] == 1
