from conftest import register, login


def test_register_success(client):
    r = register(client, "alice")
    assert r.status_code == 200
    data = r.json()
    assert data["username"] == "alice"
    assert data["email"] == "alice@example.com"
    assert data["display_name"] == "alice"  # 默认用用户名
    assert "id" in data and "created_at" in data
    assert "password" not in data and "hashed_password" not in data


def test_register_with_display_name_and_bio(client):
    r = register(client, "bob", display_name="Bob", bio="hi")
    assert r.status_code == 200
    assert r.json()["display_name"] == "Bob"
    assert r.json()["bio"] == "hi"


def test_register_duplicate_email(client):
    register(client, "alice", email="dup@example.com")
    r = register(client, "alice2", email="dup@example.com")
    assert r.status_code == 400
    assert "Email" in r.json()["detail"]


def test_register_duplicate_username(client):
    register(client, "alice", email="a1@example.com")
    r = register(client, "alice", email="a2@example.com")
    assert r.status_code == 400
    assert "Username" in r.json()["detail"]


def test_register_invalid_email(client):
    r = register(client, "carol", email="not-an-email")
    assert r.status_code == 422


def test_register_short_password(client):
    r = register(client, "dave", password="123")
    assert r.status_code == 422


def test_register_short_username(client):
    r = register(client, "x")
    assert r.status_code == 422


def test_login_success(client):
    register(client, "alice")
    r = login(client, "alice")
    assert r.status_code == 200
    body = r.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]


def test_login_wrong_password(client):
    register(client, "alice")
    r = login(client, "alice", "wrongpass")
    assert r.status_code == 401


def test_login_nonexistent_user(client):
    r = login(client, "ghost", "whatever")
    assert r.status_code == 401


def test_login_long_password_no_crash(client):
    # 超过 bcrypt 72 字节上限，不应崩溃
    long_pw = "p" * 200
    register(client, "long", password=long_pw)
    r = login(client, "long", long_pw)
    assert r.status_code == 200


def test_token_form_login_success(client):
    """OAuth2 表单登录端点（供 Swagger Authorize 使用）。"""
    register(client, "alice")
    r = client.post("/api/auth/token", data={"username": "alice", "password": "secret123"})
    assert r.status_code == 200
    assert r.json()["token_type"] == "bearer"


def test_token_form_login_wrong_password(client):
    register(client, "alice")
    r = client.post("/api/auth/token", data={"username": "alice", "password": "nope"})
    assert r.status_code == 401
