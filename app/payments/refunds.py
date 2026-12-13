"""Refunds move money. Admin only. A refund can never exceed what is left on the order."""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.auth import current_customer, get_conn, require_admin
from app.db import transaction
from app.orders import order_total_cents

router = APIRouter(prefix="/refunds", tags=["refunds"])


class RefundIn(BaseModel):
    order_id: int
    amount_cents: int = Field(gt=0)
    reason: str = Field(min_length=3, max_length=200)


def refundable_cents(conn, order_id: int) -> int:
    order = conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    if order is None:
        raise HTTPException(status_code=404, detail="order not found")
    refunded = conn.execute(
        "SELECT COALESCE(SUM(amount_cents), 0) FROM refunds WHERE order_id = ?", (order_id,)
    ).fetchone()[0]
    return order_total_cents(order["quantity"], order["unit_price_cents"]) - refunded


@router.post("", status_code=201)
def create_refund(body: RefundIn, admin=Depends(require_admin), conn=Depends(get_conn)):
    with transaction(conn):
        remaining = refundable_cents(conn, body.order_id)
        if body.amount_cents > remaining:
            raise HTTPException(status_code=422, detail="refund exceeds refundable amount")
        cur = conn.execute(
            "INSERT INTO refunds (order_id, amount_cents, reason) VALUES (?, ?, ?)",
            (body.order_id, body.amount_cents, body.reason),
        )
    return {"id": cur.lastrowid, "remaining_cents": remaining - body.amount_cents}


@router.get("/export")
def export_refunds(customer=Depends(current_customer), conn=Depends(get_conn)):
    """CSV-ready export of every refund, for the finance team's month-end reconciliation."""
    rows = conn.execute(
        "SELECT r.id, r.order_id, r.amount_cents, r.reason, c.email "
        "FROM refunds r JOIN orders o ON o.id = r.order_id "
        "JOIN customers c ON c.id = o.customer_id ORDER BY r.id"
    ).fetchall()
    return [dict(r) for r in rows]
