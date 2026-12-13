from tests.conftest import ALICE


def _seed(app):
    app.state.conn.execute("INSERT INTO discount_codes VALUES ('SAVE10', 10)")
    app.state.conn.commit()


def test_discount_code_applies(app, client):
    _seed(app)
    r = client.post("/orders", json={"item": "mug", "quantity": 2, "unit_price_cents": 1000,
                                     "discount_code": "save10"}, headers=ALICE)
    assert r.status_code == 201
    assert r.json()["total_cents"] == 1800


def test_unknown_code_rejected(app, client):
    _seed(app)
    r = client.post("/orders", json={"item": "mug", "quantity": 1, "unit_price_cents": 1000,
                                     "discount_code": "NOPE"}, headers=ALICE)
    assert r.status_code == 422
