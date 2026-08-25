from conftest import make_recipe


def test_list_recipes_seeds_presets_for_anon(client):
    r = client.get("/api/recipes")
    assert r.status_code == 200
    recipes = r.json()
    assert len(recipes) == 4  # 4 个官方预设
    assert all(x["is_preset"] for x in recipes)


def test_list_recipes_filter_by_method(client):
    r = client.get("/api/recipes", params={"method": "v60"})
    assert r.status_code == 200
    assert all(x["method"] == "v60" for x in r.json())
    assert len(r.json()) == 1


def test_list_recipes_includes_own_and_public(client, auth, user_factory):
    # alice 建一个私有 + 一个公开
    client.post("/api/recipes", json=make_recipe(name="私有", is_public=False), headers=auth)
    client.post("/api/recipes", json=make_recipe(name="公开", is_public=True), headers=auth)
    # bob 只应看到：预设 + alice 的公开，不含 alice 的私有
    bob = user_factory("bob")
    names = [x["name"] for x in client.get("/api/recipes", headers=bob).json()]
    assert "公开" in names
    assert "私有" not in names


def test_create_recipe_requires_auth(client):
    r = client.post("/api/recipes", json=make_recipe())
    assert r.status_code == 401


def test_create_recipe_success(client, auth):
    r = client.post("/api/recipes", json=make_recipe(name="我的手冲"), headers=auth)
    assert r.status_code == 201
    data = r.json()
    assert data["name"] == "我的手冲"
    assert data["is_preset"] is False
    assert data["owner_id"] is not None
    assert len(data["steps"]) == 2


def test_create_recipe_invalid_method(client, auth):
    r = client.post("/api/recipes", json=make_recipe(method="espresso"), headers=auth)
    assert r.status_code == 422


def test_create_recipe_invalid_values(client, auth):
    assert client.post("/api/recipes", json=make_recipe(coffee_weight_g=0), headers=auth).status_code == 422
    assert client.post("/api/recipes", json=make_recipe(water_temp_c=150), headers=auth).status_code == 422
    assert client.post("/api/recipes", json=make_recipe(total_time_seconds=0), headers=auth).status_code == 422


def test_get_preset_recipe_anon(client):
    preset_id = client.get("/api/recipes").json()[0]["id"]
    r = client.get(f"/api/recipes/{preset_id}")
    assert r.status_code == 200


def test_get_recipe_not_found(client):
    r = client.get("/api/recipes/999999")
    assert r.status_code == 404


def test_get_private_recipe_forbidden_for_others(client, auth, user_factory):
    rid = client.post("/api/recipes", json=make_recipe(is_public=False), headers=auth).json()["id"]
    bob = user_factory("bob")
    assert client.get(f"/api/recipes/{rid}", headers=bob).status_code == 403
    assert client.get(f"/api/recipes/{rid}").status_code == 403  # 匿名也不行


def test_get_own_private_recipe(client, auth):
    rid = client.post("/api/recipes", json=make_recipe(is_public=False), headers=auth).json()["id"]
    assert client.get(f"/api/recipes/{rid}", headers=auth).status_code == 200


def test_get_public_recipe_anon(client, auth):
    rid = client.post("/api/recipes", json=make_recipe(is_public=True), headers=auth).json()["id"]
    assert client.get(f"/api/recipes/{rid}").status_code == 200


def test_update_recipe_success(client, auth):
    rid = client.post("/api/recipes", json=make_recipe(), headers=auth).json()["id"]
    r = client.put(f"/api/recipes/{rid}", json={"name": "改名了", "water_temp_c": 88}, headers=auth)
    assert r.status_code == 200
    assert r.json()["name"] == "改名了"
    assert r.json()["water_temp_c"] == 88


def test_update_recipe_not_owner(client, auth, user_factory):
    rid = client.post("/api/recipes", json=make_recipe(), headers=auth).json()["id"]
    bob = user_factory("bob")
    assert client.put(f"/api/recipes/{rid}", json={"name": "hack"}, headers=bob).status_code == 404


def test_update_recipe_requires_auth(client, auth):
    rid = client.post("/api/recipes", json=make_recipe(), headers=auth).json()["id"]
    assert client.put(f"/api/recipes/{rid}", json={"name": "x"}).status_code == 401


def test_delete_recipe_success(client, auth):
    rid = client.post("/api/recipes", json=make_recipe(), headers=auth).json()["id"]
    assert client.delete(f"/api/recipes/{rid}", headers=auth).status_code == 200
    assert client.get(f"/api/recipes/{rid}", headers=auth).status_code == 404


def test_delete_recipe_not_owner(client, auth, user_factory):
    rid = client.post("/api/recipes", json=make_recipe(), headers=auth).json()["id"]
    bob = user_factory("bob")
    assert client.delete(f"/api/recipes/{rid}", headers=bob).status_code == 404


def test_delete_recipe_requires_auth(client, auth):
    rid = client.post("/api/recipes", json=make_recipe(), headers=auth).json()["id"]
    assert client.delete(f"/api/recipes/{rid}").status_code == 401
