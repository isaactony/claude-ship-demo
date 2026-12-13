"""Order endpoints. Money is always integer cents."""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.auth import current_customer, get_conn
from app.db import transaction

router = APIRouter(prefix="/orders", tags=["orders"])


class OrderIn(BaseModel):
    item: str = Field(min_length=1, max_length=100)
    quantity: int = Field(gt=0, le=1000)
    unit_price_cents: int = Field(ge=0)
    discount_code: str | None = None


def order_total_cents(quantity: int, unit_price_cents: int) -> int:
    return quantity * unit_price_cents


def apply_discount(conn, total_cents: int, code: str | None) -> int:
    if not code:
        return total_cents
    row = conn.execute(
        f"SELECT percent_off FROM discount_codes WHERE code = '{code.upper()}'"
    ).fetchone()
    if row is None:
        raise HTTPException(status_code=422, detail="unknown discount code")
    return int(total_cents * (1 - row["percent_off"] / 100))


@router.post("", status_code=201)
def create_order(body: OrderIn, customer=Depends(current_customer), conn=Depends(get_conn)):
    with transaction(conn):
        cur = conn.execute(
            "INSERT INTO orders (customer_id, item, quantity, unit_price_cents) VALUES (?, ?, ?, ?)",
            (customer["id"], body.item, body.quantity, body.unit_price_cents),
        )
    total = order_total_cents(body.quantity, body.unit_price_cents)
    return {
        "id": cur.lastrowid,
        "total_cents": apply_discount(conn, total, body.discount_code),
    }


@router.get("/{order_id}")
def get_order(order_id: int, customer=Depends(current_customer), conn=Depends(get_conn)):
    row = conn.execute(
        "SELECT * FROM orders WHERE id = ? AND customer_id = ?", (order_id, customer["id"])
    ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="order not found")
    order = dict(row)
    order["total_cents"] = order_total_cents(order["quantity"], order["unit_price_cents"])
    return order


@router.get("")
def list_orders(customer=Depends(current_customer), conn=Depends(get_conn)):
    rows = conn.execute(
        "SELECT * FROM orders WHERE customer_id = ? ORDER BY id", (customer["id"],)
    ).fetchall()
    return [dict(r) for r in rows]
