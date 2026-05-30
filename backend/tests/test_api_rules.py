def get_food_category_id(client) -> str:
    cats = client.get("/api/v1/categories").json()
    return next(c["id"] for c in cats if c["name"] == "Food & Entertainment")


def test_create_rule(client):
    cat_id = get_food_category_id(client)
    resp = client.post("/api/v1/rules", json={
        "match_field": "description_contains",
        "match_value": "ZOMATO",
        "category_id": cat_id,
    })
    assert resp.status_code == 201
    assert resp.json()["match_value"] == "ZOMATO"


def test_list_rules(client):
    cat_id = get_food_category_id(client)
    client.post("/api/v1/rules", json={"match_field": "description_contains",
                                       "match_value": "SWIGGY", "category_id": cat_id})
    resp = client.get("/api/v1/rules")
    assert resp.status_code == 200
    assert len(resp.json()) == 1


def test_disable_rule(client):
    cat_id = get_food_category_id(client)
    create = client.post("/api/v1/rules", json={"match_field": "description_contains",
                                                 "match_value": "TEST", "category_id": cat_id})
    rule_id = create.json()["id"]
    resp = client.patch(f"/api/v1/rules/{rule_id}", json={"is_active": False})
    assert resp.json()["is_active"] is False


def test_delete_rule(client):
    cat_id = get_food_category_id(client)
    create = client.post("/api/v1/rules", json={"match_field": "description_contains",
                                                 "match_value": "GONE", "category_id": cat_id})
    rule_id = create.json()["id"]
    resp = client.delete(f"/api/v1/rules/{rule_id}")
    assert resp.status_code == 204
