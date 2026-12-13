from tests.conftest import ADMIN, ALICE


def _order(client, qty=2, price=1000):
    return client.post("/orders", json={"item": "mug", "quantity": qty, "unit_price_cents": price}, headers=ALICE).json()["id"]


def test_admin_can_refund_partially(client):
    oid = _order(client)
    r = client.post("/refunds", json={"order_id": oid, "amount_cents": 500, "reason": "damaged"}, headers=ADMIN)
    assert r.status_code == 201
    assert r.json()["remaining_cents"] == 1500


def test_cannot_refund_more_than_total(client):
    oid = _order(client)
    client.post("/refunds", json={"order_id": oid, "amount_cents": 1500, "reason": "damaged"}, headers=ADMIN)
    r = client.post("/refunds", json={"order_id": oid, "amount_cents": 600, "reason": "again"}, headers=ADMIN)
    assert r.status_code == 422


def test_customers_cannot_refund(client):
    oid = _order(client)
    r = client.post("/refunds", json={"order_id": oid, "amount_cents": 100, "reason": "please"}, headers=ALICE)
    assert r.status_code == 403


def test_finance_export_lists_refunds(client):
    oid = _order(client)
    client.post("/refunds", json={"order_id": oid, "amount_cents": 500, "reason": "damaged"}, headers=ADMIN)
    rows = client.get("/refunds/export", headers=ADMIN).json()
    assert rows == [{"id": 1, "order_id": oid, "amount_cents": 500, "reason": "damaged",
                     "email": "alice@example.com"}]
