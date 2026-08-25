from conftest import make_brew


def test_list_posts_anon_only_public(client, auth):
    client.post("/api/social/posts", json={"title": "公开贴", "is_public": True}, headers=auth)
    client.post("/api/social/posts", json={"title": "私密贴", "is_public": False}, headers=auth)
    r = client.get("/api/social/posts")
    assert r.status_code == 200
    titles = [p["title"] for p in r.json()]
    assert "公开贴" in titles
    assert "私密贴" not in titles


def test_create_post_requires_auth(client):
    assert client.post("/api/social/posts", json={"title": "x"}).status_code == 401


def test_create_post_success_sets_username(client, auth):
    r = client.post("/api/social/posts", json={"title": "我的分享", "content": "好喝"}, headers=auth)
    assert r.status_code == 200
    data = r.json()
    assert data["title"] == "我的分享"
    assert data["username"] == "alice"
    assert data["user_id"] is not None


def test_create_post_missing_title(client, auth):
    assert client.post("/api/social/posts", json={"content": "无标题"}, headers=auth).status_code == 422


def test_create_post_with_own_brew(client, auth):
    bid = client.post("/api/brews", json=make_brew(), headers=auth).json()["id"]
    r = client.post("/api/social/posts", json={"title": "带记录", "brew_id": bid}, headers=auth)
    assert r.status_code == 200
    assert r.json()["brew_id"] == bid


def test_create_post_with_others_brew_rejected(client, auth, user_factory):
    bid = client.post("/api/brews", json=make_brew(), headers=auth).json()["id"]
    bob = user_factory("bob")
    r = client.post("/api/social/posts", json={"title": "偷", "brew_id": bid}, headers=bob)
    assert r.status_code == 404


def test_create_post_with_invalid_brew(client, auth):
    r = client.post("/api/social/posts", json={"title": "无效", "brew_id": 999999}, headers=auth)
    assert r.status_code == 404


def test_list_posts_includes_username(client, auth):
    client.post("/api/social/posts", json={"title": "hi"}, headers=auth)
    r = client.get("/api/social/posts")
    assert r.json()[0]["username"] == "alice"


def test_delete_own_post(client, auth):
    pid = client.post("/api/social/posts", json={"title": "待删"}, headers=auth).json()["id"]
    assert client.delete(f"/api/social/posts/{pid}", headers=auth).status_code == 200
    assert client.get("/api/social/posts").json() == []


def test_delete_others_post_rejected(client, auth, user_factory):
    pid = client.post("/api/social/posts", json={"title": "别人的"}, headers=auth).json()["id"]
    bob = user_factory("bob")
    assert client.delete(f"/api/social/posts/{pid}", headers=bob).status_code == 404


def test_delete_post_requires_auth(client, auth):
    pid = client.post("/api/social/posts", json={"title": "x"}, headers=auth).json()["id"]
    assert client.delete(f"/api/social/posts/{pid}").status_code == 401


def test_delete_post_not_found(client, auth):
    assert client.delete("/api/social/posts/999999", headers=auth).status_code == 404
