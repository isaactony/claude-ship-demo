from fastapi import FastAPI

from app import db
from app.orders import router as orders_router
from app.payments.refunds import router as refunds_router


def create_app(db_path: str | None = None) -> FastAPI:
    app = FastAPI(title="Orders API")
    app.state.conn = db.connect(db_path)
    db.init(app.state.conn)
    app.include_router(orders_router)
    app.include_router(refunds_router)

    @app.get("/health")
    def health():
        return {"ok": True}

    return app


app = create_app()
