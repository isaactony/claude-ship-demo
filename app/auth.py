"""API-key authentication. Customers send `X-API-Key`; admins have is_admin=1."""
from fastapi import Depends, Header, HTTPException, Request


def get_conn(request: Request):
    return request.app.state.conn


def current_customer(x_api_key: str = Header(...), conn=Depends(get_conn)):
    row = conn.execute(
        "SELECT id, email, is_admin FROM customers WHERE api_key = ?", (x_api_key,)
    ).fetchone()
    if row is None:
        raise HTTPException(status_code=401, detail="invalid api key")
    return dict(row)


def require_admin(customer=Depends(current_customer)):
    if not customer["is_admin"]:
        raise HTTPException(status_code=403, detail="admin only")
    return customer
