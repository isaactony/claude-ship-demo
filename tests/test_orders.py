from tests.conftest import ALICE, BOB


def test_requires_api_key(client):
    assert client.get("/orders").status_code == 422
    assert client.get("/orders", headers={"X-API-Key": "nope"}).status_code == 401


def test_create_and_get_order(client):
    r = client.post("/orders", json={"item": "mug", "quantity": 3, "unit_price_cents": 1250}, headers=ALICE)
    assert r.status_code == 201
    assert r.json()["total_cents"] == 3750
    got = client.get(f"/orders/{r.json()['id']}", headers=ALICE).json()
    assert got["item"] == "mug" and got["total_cents"] == 3750


def test_customers_cannot_see_each_others_orders(client):
    oid = client.post("/orders", json={"item": "mug", "quantity": 1, "unit_price_cents": 100}, headers=ALICE).json()["id"]
    assert client.get(f"/orders/{oid}", headers=BOB).status_code == 404
    assert client.get("/orders", headers=BOB).json() == []


def test_rejects_bad_quantity(client):
    r = client.post("/orders", json={"item": "mug", "quantity": 0, "unit_price_cents": 100}, headers=ALICE)
    assert r.status_code == 422


def test_cancel_order(client):
    oid = client.post("/orders", json={"item": "mug", "quantity": 1, "unit_price_cents": 100}, headers=ALICE).json()["id"]
    assert client.post(f"/orders/{oid}/cancel", headers=ALICE).json()["status"] == "cancelled"
    assert client.post(f"/orders/{oid}/cancel", headers=ALICE).status_code == 409


def test_cannot_cancel_someone_elses_order(client):
    oid = client.post("/orders", json={"item": "mug", "quantity": 1, "unit_price_cents": 100}, headers=ALICE).json()["id"]
    assert client.post(f"/orders/{oid}/cancel", headers=BOB).status_code == 409
