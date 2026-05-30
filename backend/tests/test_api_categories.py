def test_list_categories_seeded(client):
    resp = client.get("/api/v1/categories")
    assert resp.status_code == 200
    names = [c["name"] for c in resp.json()]
    assert "Other" in names
    assert "Income / Salary" in names
    assert len(names) == 10


def test_create_custom_category(client):
    resp = client.post("/api/v1/categories", json={"name": "Pets", "color": "#a855f7"})
    assert resp.status_code == 201
    assert resp.json()["name"] == "Pets"
    assert resp.json()["is_system"] is False


def test_create_duplicate_category_returns_409(client):
    client.post("/api/v1/categories", json={"name": "Pets", "color": "#a855f7"})
    resp = client.post("/api/v1/categories", json={"name": "Pets", "color": "#a855f7"})
    assert resp.status_code == 409


def test_delete_system_category_returns_403(client):
    cats = client.get("/api/v1/categories").json()
    system_id = next(c["id"] for c in cats if c["is_system"])
    resp = client.delete(f"/api/v1/categories/{system_id}")
    assert resp.status_code == 403


def test_delete_custom_category(client):
    create = client.post("/api/v1/categories", json={"name": "TempCat", "color": "#000000"})
    cat_id = create.json()["id"]
    resp = client.delete(f"/api/v1/categories/{cat_id}")
    assert resp.status_code == 204
