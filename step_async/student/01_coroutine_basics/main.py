# =====================================================================
#  [비동기 01] 코루틴 기본 — async / await / gather / create_task  (학생용)
# =====================================================================
#  🎯 목표
#    - async def 함수를 "호출"하면 실행되지 않고 코루틴 객체가 만들어짐을 안다.
#    - 순차 await  vs  asyncio.gather  vs  asyncio.create_task 의 시간 차이를 측정한다.
#    - async 함수 안에서 time.sleep 을 쓰면 동시 실행이 깨지는 것을 확인한다.
#
#  📚 작업 순서 : TODO 1 → 6
#  ▶ 실행 : python main.py
#  ✅ 채점 : pytest -v     (8개 모두 PASSED 이면 완성)
#  ✅ 완성 기준 (python main.py) : [2] 약 6초 · [3] 약 3초 · [4] 약 3초 · [5] 약 6초
# =====================================================================
import asyncio
import time

START = time.perf_counter()


def elapsed() -> str:
    """시작 후 몇 초 지났는지 (완성본 제공)"""
    return f"{time.perf_counter() - START:5.2f}s"


# ---------------------------------------------------------------------
# [1] 교재 예제 (완성본 제공) — 실행 결과와 걸린 시간을 먼저 관찰하세요
# ---------------------------------------------------------------------
async def func1():
    print("func1: Start")
    await asyncio.sleep(2)
    print("func1: End")


async def func2():
    print("func2: Start")
    await asyncio.sleep(1)
    print("func2: End")


async def book_example():
    await asyncio.gather(func1(), func2())


# ---------------------------------------------------------------------
# [2] 아침 준비 — 물 끓이기 · 토스트 굽기 · 계란 삶기
# ---------------------------------------------------------------------
async def cook(name: str, seconds: float) -> str:
    # TODO 1: 요리 하나
    #   ① print(f"  [{elapsed()}] {name} 시작")
    #   ② seconds 초 동안 "비동기로" 기다리기  → await asyncio.sleep(seconds)
    #   ③ print(f"  [{elapsed()}] {name} 끝")
    #   ④ return f"{name} 완료"
    pass


async def run_sequential(jobs: list[tuple[str, float]]) -> list[str]:
    # TODO 2: 순차 await — 하나 끝나면 다음
    #   ① results = []
    #   ② for name, seconds in jobs:  →  result = await cook(name, seconds)  →  results.append(result)
    #   ③ return results
    pass


async def run_concurrent(jobs: list[tuple[str, float]]) -> list[str]:
    # TODO 3: asyncio.gather 로 한꺼번에
    #   ① coros = [cook(name, seconds) for name, seconds in jobs]    ← 호출만 (아직 실행 X)
    #   ② results = await asyncio.gather(*coros)                     ← * 로 펼쳐서 전달
    #   ③ return list(results)
    #   💡 결과 순서는 "끝난 순서"일까, "넘긴 순서"일까? 실행해서 확인!
    pass


async def run_with_tasks(jobs: list[tuple[str, float]]) -> list[str]:
    # TODO 4: asyncio.create_task — 만드는 즉시 출발
    #   ① tasks = [asyncio.create_task(cook(name, seconds)) for name, seconds in jobs]
    #   ② print(f"  [{elapsed()}] 태스크 {len(tasks)}개 등록 — 기다리는 동안 다른 일을 할 수 있음")
    #   ③ 각 task 를 차례로 await 해서 결과를 리스트에 모아 return
    pass


async def blocking_cook(name: str, seconds: float) -> str:
    # TODO 5: ❌ 일부러 잘못 만들기 — cook 과 같지만 대기를 time.sleep(seconds) 로 (await 없이)
    #   print 문구는  f"  [{elapsed()}] {name} 시작 (블로킹)"  /  f"  [{elapsed()}] {name} 끝 (블로킹)"
    #   return f"{name} 완료"
    pass


async def run_blocking(jobs: list[tuple[str, float]]) -> list[str]:
    """gather 로 묶어도 blocking_cook 은 하나씩 실행됨 (완성본 제공)"""
    return list(await asyncio.gather(*(blocking_cook(n, s) for n, s in jobs)))


def coroutine_is_not_run() -> str:
    # TODO 6: async 함수를 await 없이 호출하면 무엇이 나올까?
    #   ① coro = cook("호출만 함", 0)          ← '시작' 출력이 나오는지 관찰
    #   ② kind = type(coro).__name__
    #   ③ coro.close()                         ← 실행 안 한 코루틴 정리 (안 하면 경고)
    #   ④ return kind
    pass


# ---------------------------------------------------------------------
# 실행부 (완성본 제공)
# ---------------------------------------------------------------------
JOBS = [("물 끓이기", 3), ("토스트 굽기", 2), ("계란 삶기", 1)]


async def main():
    global START

    print("=" * 60)
    print("[0] async 함수를 await 없이 호출하면? →", coroutine_is_not_run())

    print("=" * 60, "\n[1] 교재 예제 (gather)")
    t = time.perf_counter()
    await book_example()
    print(f"→ 걸린 시간: {time.perf_counter() - t:.2f}초")

    for title, runner in [("[2] 순차 await", run_sequential),
                          ("[3] asyncio.gather", run_concurrent),
                          ("[4] asyncio.create_task", run_with_tasks),
                          ("[5] ❌ async 안의 time.sleep", run_blocking)]:
        print("=" * 60, f"\n{title}")
        START = time.perf_counter()
        results = await runner(JOBS)
        print(f"→ 결과: {results}")
        print(f"→ 걸린 시간: {time.perf_counter() - START:.2f}초")


if __name__ == "__main__":
    asyncio.run(main())

# ---------------------------------------------------------------------
# 🤔 생각해 보기
#   1) [1] 교재 예제는 왜 3초가 아니라 2초일까?
#   2) [3] gather 의 결과 리스트 순서는 끝난 순서와 같을까?
#   3) [5] 는 gather 로 묶었는데 왜 6초나 걸릴까? (힌트: await 가 없다)
#   4) [0] async 함수를 await 없이 호출하면 왜 '시작'이 출력되지 않을까?
# ---------------------------------------------------------------------
