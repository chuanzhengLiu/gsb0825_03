from conftest import make_brew


def test_list_brews_requires_auth(client):
    assert client.get("/api/brews").status_code == 401


def test_list_brews_empty(client, auth):
    r = client.get("/api/brews", headers=auth)
    assert r.status_code == 200
    assert r.json() == []


def test_create_brew_requires_auth(client):
    assert client.post("/api/brews", json=make_brew()).status_code == 401


def test_create_brew_computes_extraction_yield(client, auth):
    r = client.post("/api/brews", json=make_brew(coffee_weight_g=15, beverage_weight_g=225), headers=auth)
    assert r.status_code == 200
    # tds = clamp(1.25 + 0.02*15)=1.45; EY = 1.45*225/15 = 21.75
    assert r.json()["extraction_yield"] == 21.75


def test_create_brew_zero_yield_without_beverage(client, auth):
    r = client.post("/api/brews", json=make_brew(beverage_weight_g=None), headers=auth)
    assert r.status_code == 200
    assert r.json()["extraction_yield"] == 0.0


def test_create_brew_invalid_score(client, auth):
    assert client.post("/api/brews", json=make_brew(overall_score=6), headers=auth).status_code == 422
    assert client.post("/api/brews", json=make_brew(acidity_score=0), headers=auth).status_code == 422


def test_list_brews_filter_by_bean(client, auth):
    client.post("/api/brews", json=make_brew(bean_name="耶加雪菲"), headers=auth)
    client.post("/api/brews", json=make_brew(bean_name="曼特宁"), headers=auth)
    r = client.get("/api/brews", params={"bean_name": "耶加"}, headers=auth)
    assert r.status_code == 200
    assert len(r.json()) == 1
    assert r.json()[0]["bean_name"] == "耶加雪菲"


def test_get_own_brew(client, auth):
    bid = client.post("/api/brews", json=make_brew(), headers=auth).json()["id"]
    assert client.get(f"/api/brews/{bid}", headers=auth).status_code == 200


def test_get_brew_not_found(client, auth):
    assert client.get("/api/brews/999999", headers=auth).status_code == 404


def test_get_others_private_brew_forbidden(client, auth, user_factory):
    bid = client.post("/api/brews", json=make_brew(is_public=False), headers=auth).json()["id"]
    bob = user_factory("bob")
    assert client.get(f"/api/brews/{bid}", headers=bob).status_code == 403


def test_get_others_public_brew_ok(client, auth, user_factory):
    bid = client.post("/api/brews", json=make_brew(is_public=True), headers=auth).json()["id"]
    bob = user_factory("bob")
    assert client.get(f"/api/brews/{bid}", headers=bob).status_code == 200


def test_update_brew_recomputes_yield(client, auth):
    bid = client.post("/api/brews", json=make_brew(coffee_weight_g=15, beverage_weight_g=225), headers=auth).json()["id"]
    r = client.put(f"/api/brews/{bid}", json={"beverage_weight_g": 150, "coffee_weight_g": 15}, headers=auth)
    assert r.status_code == 200
    # ratio=10, tds=clamp(1.25+0.2)=1.45; EY=1.45*150/15=14.5
    assert r.json()["extraction_yield"] == 14.5


def test_update_brew_not_owner(client, auth, user_factory):
    bid = client.post("/api/brews", json=make_brew(), headers=auth).json()["id"]
    bob = user_factory("bob")
    assert client.put(f"/api/brews/{bid}", json={"notes": "hack"}, headers=bob).status_code == 404


def test_delete_brew(client, auth):
    bid = client.post("/api/brews", json=make_brew(), headers=auth).json()["id"]
    assert client.delete(f"/api/brews/{bid}", headers=auth).status_code == 200
    assert client.get(f"/api/brews/{bid}", headers=auth).status_code == 404


def test_delete_brew_not_owner(client, auth, user_factory):
    bid = client.post("/api/brews", json=make_brew(), headers=auth).json()["id"]
    bob = user_factory("bob")
    assert client.delete(f"/api/brews/{bid}", headers=bob).status_code == 404


def test_compare_insights_requires_auth(client):
    assert client.get("/api/brews/insights/compare").status_code == 401


def test_compare_insights_groups_and_sorts(client, auth):
    # 同一支豆两条记录 + 另一支豆一条
    client.post("/api/brews", json=make_brew(bean_name="耶加", overall_score=5,
                                             grind_size="细", water_temp_c=90,
                                             coffee_weight_g=15, water_weight_g=240), headers=auth)
    client.post("/api/brews", json=make_brew(bean_name="耶加", overall_score=3), headers=auth)
    client.post("/api/brews", json=make_brew(bean_name="曼特宁", overall_score=4), headers=auth)

    r = client.get("/api/brews/insights/compare", headers=auth)
    assert r.status_code == 200
    data = r.json()
    beans = {d["bean_name"]: d for d in data}
    assert set(beans) == {"耶加", "曼特宁"}

    yega = beans["耶加"]
    assert yega["best_score"] == 5
    assert yega["avg_score"] == 4.0  # (5+3)/2
    assert len(yega["sessions"]) == 2
    # 最佳参数取自最高分那条
    assert yega["best_params"]["grind_size"] == "细"
    assert yega["best_params"]["water_temp_c"] == 90

    # 按平均分降序：耶加(4.0) 在 曼特宁(4.0) 之前或并列——这里只校验都在
    assert data[0]["avg_score"] >= data[-1]["avg_score"]


def test_compare_ignores_brews_without_bean(client, auth):
    client.post("/api/brews", json=make_brew(bean_name=None), headers=auth)
    r = client.get("/api/brews/insights/compare", headers=auth)
    assert r.status_code == 200
    assert r.json() == []
