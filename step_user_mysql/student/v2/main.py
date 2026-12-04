"""회원 관리 v2 — v1을 역할별 파일로 나눈 구조

app/
├── config.py        DB 접속 정보 (환경변수)
├── database.py      연결, get_db 의존성, 테이블 생성
├── schemas.py       Pydantic 모델
├── security.py      bcrypt
├── crud.py          SQL만 (conn을 매개변수로 받음)
├── services.py      업무 규칙 (중복·본인 확인)
└── routers/
    ├── api_users.py JSON API  (/api/users)
    └── pages.py     HTML 화면

실행: (v2 폴더에서) uvicorn main:app --reload
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import init_db
from app.routers import api_users, pages


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()  # 서버 시작 시 DB·테이블 생성
    yield


app = FastAPI(title="회원 관리 v2", lifespan=lifespan)
app.include_router(api_users.router)
app.include_router(pages.router)
