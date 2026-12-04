# FastAPI 회원 관리 (MySQL · PyMySQL · bcrypt)

회원가입 · 조회 · 비밀번호 수정 · 탈퇴를 **JSON API**와 **HTML 화면** 두 가지로 제공하는 FastAPI 서버입니다.
ORM 없이 SQL을 직접 쓰고, 같은 기능을 두 번 만들었습니다.

| 버전 | 구조 | 핵심 |
|---|---|---|
| [`v1/`](v1) | `main.py` 한 파일 | DB 연결 · SQL · 업무 규칙 · 라우트를 한곳에서 흐름대로 |
| [`v2/`](v2) | 역할별 파일 + `APIRouter` | 계층 분리, 요청마다 연결을 넣어 주는 `Depends(get_db)` |

> AI 부트캠프 FastAPI 실습(2026-11-27 ~ 12-01)입니다. 폴더 뼈대와 HTML 템플릿(`templates/`)은 강사님 제공 자료이고, DB · 보안 · 모델 · CRUD · 업무 규칙 · 라우트 코드는 직접 작성했습니다. 이후 포트폴리오용으로 버그를 고치고 테스트를 붙였습니다([아래](#포트폴리오로-정리하며-고친-것)).

## 기술 스택

Python 3.11+ · FastAPI · Pydantic v2 · MySQL 8 · PyMySQL · bcrypt · Jinja2 · pytest

## v2 구조

```mermaid
flowchart LR
    C[클라이언트<br/>Postman · 브라우저] --> R1[routers/api_users.py<br/>JSON API]
    C --> R2[routers/pages.py<br/>HTML 화면]
    R1 --> S[services.py<br/>중복 가입 · 본인 확인]
    R2 --> S
    S --> SEC[security.py<br/>bcrypt]
    S --> CR[crud.py<br/>SQL만]
    CR --> DB[(MySQL<br/>user)]
    G[database.py<br/>get_db] -. 요청마다 conn 주입 .-> R1 & R2
```

```
v2/
├── main.py               앱 생성 + 라우터 등록 + lifespan(init_db)
├── app/
│   ├── config.py         DB 접속 정보 (환경변수)
│   ├── database.py       연결 · get_db(yield 후 close) · 테이블 생성
│   ├── schemas.py        UserCreate · UserOut · PasswordUpdate · UserDelete · MessageOut
│   ├── security.py       hash_password · verify_password
│   ├── crud.py           create · get · update · delete (conn을 매개변수로)
│   ├── services.py       signup(409+rollback) · check_password(404/401) · change_password(400)
│   └── routers/
│       ├── api_users.py  /api/users
│       └── pages.py      / · /signup · /users/{id}
└── templates/
```

## API

| 기능 | 메서드 · 경로 | 요청 | 성공 | 실패 |
|---|---|---|---|---|
| 회원가입 | `POST /api/users` | name · phone(`010-1234-5678`) · password(8~20자) | 201 + 회원 정보(비밀번호 제외) | 422 형식 오류 · 409 중복 휴대폰 |
| 목록 | `GET /api/users` | - | 200 | - |
| 상세 | `GET /api/users/{id}` | - | 200 | 404 |
| 비밀번호 수정 | `PUT /api/users/{id}/password` | current_password · new_password | 200 | 401 현재 비밀번호 틀림 · 400 같은 비밀번호 · 404 |
| 탈퇴 | `DELETE /api/users/{id}` | password | 200 | 401 · 404 |

HTML 화면은 `/`(목록) · `/signup` · `/users/{id}`(상세 · 비밀번호 수정 · 탈퇴)입니다. 폼은 POST만 보낼 수 있어 수정 · 탈퇴도 POST로 받고, 성공하면 **303 리다이렉트(PRG 패턴)** 로 새로고침해도 다시 전송되지 않게 했습니다.

Postman 컬렉션: [`../postman/회원관리_API.postman_collection.json`](../postman/회원관리_API.postman_collection.json)

## 설계에서 신경 쓴 점

- **비밀번호는 bcrypt 해시로만 저장**합니다. 조회 SQL은 `password` 컬럼을 고르지 않고, 응답 모델 `UserOut`에도 없습니다.
- **SQL 인젝션 방지**를 위해 모든 값을 `%s` 파라미터 바인딩으로 넘깁니다.
- **중복 가입은 DB가 막습니다.** `phone UNIQUE` 위반(`IntegrityError`)을 409로 바꾸고, v2에서는 `rollback()`으로 연결을 깨끗하게 되돌립니다.
- **v2의 `get_db`** 는 `yield`로 연결을 넘기고 `finally`에서 닫습니다. 그래서 crud 함수는 연결을 직접 열거나 닫지 않습니다.
- **업무 규칙은 `services.py` 한곳에** 둡니다. JSON API와 HTML 화면이 같은 규칙(404 · 401 · 400 · 409)을 씁니다.

## 실행

MySQL 8이 실행 중이어야 합니다. 서버가 시작될 때 DB와 `user` 테이블을 자동으로 만듭니다(직접 만들려면 [`../sql/schema.sql`](../sql/schema.sql)).

```bash
cd v2                      # 또는 v1
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export DB_PASSWORD=비밀번호   # 나머지 기본값은 .env.example 참고
uvicorn main:app --reload  # http://127.0.0.1:8000 , 문서는 /docs
```

## 테스트

실제 MySQL에 **테스트 전용 DB(`member_test`)** 를 만들어 돌립니다. v1과 v2는 같은 테스트 11개를 통과합니다.

```bash
cd v2 && DB_PASSWORD=비밀번호 pytest ../tests -q   # v1도 같은 방법
```

검사 항목: 가입 201 · 응답에 비밀번호 없음 · 형식 오류 422 · 중복 409 · 404 메시지 · 비밀번호 수정(401/400/200) 뒤 새 비밀번호로만 탈퇴 · DB에 bcrypt 해시(`$2b$`)로 저장 · 화면 가입 303 + 완료 메시지 · 화면 오류 시 입력값 유지(비밀번호는 다시 보여 주지 않음) · 화면 비밀번호 길이 검증 · 화면 탈퇴 401 메시지.

## 포트폴리오로 정리하며 고친 것

수업 때 작성한 원본에 같은 테스트를 돌려서 찾은 문제를 고쳤습니다.

| 버전 | 문제 | 원인 | 수정 |
|---|---|---|---|
| v1 | 없는 회원 조회 시 404가 아니라 **500** | `detail={user_id} + "..."`(set + str → `TypeError`) | 문자열 메시지로 변경 |
| v1 | DB 이름 · 비밀번호가 코드에 고정 | 설정이 코드 안에 있음 | 환경변수(`DB_*`)로 분리 |
| v2 | 화면에서 비밀번호를 바꿀 때 **8~20자 검증이 빠짐** | `PasswordUpdate` 모델을 거치지 않음 | 모델로 검증하고 400 + 안내 메시지 표시 |
| v2 | 가입 실패 화면이 **200**으로 응답 | 상태 코드 미지정 | 형식 오류 400 · 중복 409 반환 |
| v2 | 가입 완료 메시지가 안 뜸 | 리다이렉트에 `?msg=signup` 누락 | 추가 |
| 공통 | 응답 문구 오타("비밀변호", "현재 비밀번호가 같습니다") · `example=` 오타(`exmaple`) | - | 수정, Pydantic v2 `examples=`로 통일 |
