"""v1, v2 공통 테스트.

실행할 버전 폴더에서 돌린다 (템플릿 경로가 상대 경로라서):
    cd v2 && DB_NAME=member_test DB_PASSWORD=... pytest ../tests
"""
import os
import sys

import pytest

os.environ.setdefault("DB_NAME", "member_test")  # 실제 DB를 건드리지 않도록 테스트 전용 DB
sys.path.insert(0, os.getcwd())

from fastapi.testclient import TestClient  # noqa: E402

import main  # noqa: E402  (현재 폴더의 v1/main.py 또는 v2/main.py)


@pytest.fixture()
def client():
    with TestClient(main.app) as c:  # lifespan 실행 → DB·테이블 생성
        _truncate()
        yield c


def _truncate():
    import pymysql

    conn = pymysql.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.environ["DB_NAME"],
    )
    with conn, conn.cursor() as cur:
        cur.execute("TRUNCATE TABLE user")
