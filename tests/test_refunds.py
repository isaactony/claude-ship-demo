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


def test_large_refund_needs_chargeback_reason(client):
    oid = _order(client, qty=1, price=600_000)
    r = client.post("/refunds", json={"order_id": oid, "amount_cents": 550_000, "reason": "damaged"}, headers=ADMIN)
    assert r.status_code == 422
    r = client.post("/refunds", json={"order_id": oid, "amount_cents": 550_000, "reason": "chargeback #881"}, headers=ADMIN)
    assert r.status_code == 201
