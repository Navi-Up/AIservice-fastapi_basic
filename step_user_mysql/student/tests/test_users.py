SIGNUP = {"name": "홍길동", "phone": "010-1234-5678", "password": "pass1234"}


def signup(client, **over):
    return client.post("/api/users", json={**SIGNUP, **over})


# ---------- JSON API ----------
def test_signup_returns_201_without_password(client):
    res = signup(client)
    assert res.status_code == 201
    body = res.json()
    assert body["name"] == "홍길동"
    assert "password" not in body


def test_signup_validation_422(client):
    assert signup(client, phone="01012345678").status_code == 422
    assert signup(client, password="short").status_code == 422


def test_duplicate_phone_409(client):
    signup(client)
    res = signup(client, name="김철수")
    assert res.status_code == 409


def test_list_and_detail(client):
    uid = signup(client).json()["id"]
    assert [u["id"] for u in client.get("/api/users").json()] == [uid]
    assert client.get(f"/api/users/{uid}").json()["phone"] == "010-1234-5678"


def test_detail_not_found_404(client):
    res = client.get("/api/users/9999")
    assert res.status_code == 404
    assert res.json()["detail"] == "회원을 찾을 수 없습니다."


def test_change_password_flow(client):
    uid = signup(client).json()["id"]
    url = f"/api/users/{uid}/password"
    wrong = client.put(url, json={"current_password": "nope1234", "new_password": "newpass99"})
    assert wrong.status_code == 401
    same = client.put(url, json={"current_password": "pass1234", "new_password": "pass1234"})
    assert same.status_code == 400
    ok = client.put(url, json={"current_password": "pass1234", "new_password": "newpass99"})
    assert ok.status_code == 200
    # 바뀐 비밀번호로만 탈퇴 가능
    assert client.request("DELETE", f"/api/users/{uid}", json={"password": "pass1234"}).status_code == 401
    assert client.request("DELETE", f"/api/users/{uid}", json={"password": "newpass99"}).status_code == 200
    assert client.get(f"/api/users/{uid}").status_code == 404


def test_password_stored_as_bcrypt_hash(client):
    import os

    import pymysql

    uid = signup(client).json()["id"]
    conn = pymysql.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.environ["DB_NAME"],
    )
    with conn, conn.cursor() as cur:
        cur.execute("SELECT password FROM user WHERE id = %s", (uid,))
        stored = cur.fetchone()[0]
    assert stored != "pass1234" and stored.startswith("$2b$")


# ---------- HTML 화면 ----------
def test_page_signup_redirects_with_message(client):
    res = client.post("/signup", data=SIGNUP, follow_redirects=False)
    assert res.status_code == 303
    assert res.headers["location"] == "/?msg=signup"
    assert "회원가입이 완료되었습니다." in client.get(res.headers["location"]).text


def test_page_signup_invalid_keeps_input_not_password(client):
    res = client.post("/signup", data={**SIGNUP, "phone": "123"})
    assert res.status_code == 400
    assert "010-1234-5678 형식" in res.text
    assert 'value="홍길동"' in res.text
    assert "pass1234" not in res.text


def test_page_change_password_validates_length(client):
    uid = signup(client).json()["id"]
    res = client.post(
        f"/users/{uid}/password",
        data={"current_password": "pass1234", "new_password": "short"},
    )
    assert res.status_code == 400
    assert "8~20자" in res.text


def test_page_withdraw_wrong_password_shows_error(client):
    uid = signup(client).json()["id"]
    res = client.post(f"/users/{uid}/delete", data={"password": "wrong123"})
    assert res.status_code == 401
    assert "비밀번호가 일치하지 않습니다." in res.text
