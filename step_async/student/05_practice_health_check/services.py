# =====================================================================
#  [비동기 05] 가짜 모니터링 대상 서버  (완성본 제공)
# =====================================================================
#  ▶ 실행 : uvicorn services:app --port 8001
#
#  GET /health/{name}?delay=0.5&code=200
#    delay 초 기다린 뒤 code 상태 코드로 응답 → 느린 서버 · 죽은 서버를 마음대로 흉내
#    예) /health/api?delay=0.3            → 0.3초 뒤 200
#        /health/db?delay=0.3&code=503    → 0.3초 뒤 503
#        /health/legacy?delay=5           → 5초 뒤 200 (타임아웃 흉내)
# =====================================================================
import asyncio

from fastapi import FastAPI, Query
from fastapi.responses import JSONResponse

app = FastAPI(title="모니터링 대상 (가짜)")


@app.get("/health/{name}")
async def health(name: str, delay: float = Query(0.5, ge=0, le=30), code: int = Query(200, ge=200, le=599)):
    await asyncio.sleep(delay)
    return JSONResponse(status_code=code, content={"service": name, "ok": code < 400})
