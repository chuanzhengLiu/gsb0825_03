def test_get_me_requires_auth(client):
    r = client.get("/api/users/me")
    assert r.status_code == 401


def test_get_me_invalid_token(client):
    r = client.get("/api/users/me", headers={"Authorization": "Bearer not.a.real.token"})
    assert r.status_code == 401


def test_get_me_success(client, auth):
    r = client.get("/api/users/me", headers=auth)
    assert r.status_code == 200
    assert r.json()["username"] == "alice"


def test_update_me_full(client, auth):
    r = client.put("/api/users/me", json={"display_name": "Alice C", "bio": "coffee lover"}, headers=auth)
    assert r.status_code == 200
    assert r.json()["display_name"] == "Alice C"
    assert r.json()["bio"] == "coffee lover"


def test_update_me_partial_keeps_other_field(client, auth):
    client.put("/api/users/me", json={"display_name": "Name1", "bio": "Bio1"}, headers=auth)
    r = client.put("/api/users/me", json={"bio": "Bio2"}, headers=auth)
    assert r.status_code == 200
    assert r.json()["bio"] == "Bio2"
    assert r.json()["display_name"] == "Name1"  # 未传的字段保持不变


def test_update_me_requires_auth(client):
    r = client.put("/api/users/me", json={"bio": "x"})
    assert r.status_code == 401
