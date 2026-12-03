"""FastAPI app creation, DB init on startup, router wiring."""
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse

from app import db
from app.errors import ConflictError, NotFoundError, ValidationError
from app.routers import actions, incidents, metrics, participants, postmortem, services, updates
from app.routers import templates


def _error_page(status):
    def handler(request: Request, exc: Exception) -> HTMLResponse:
        message = getattr(exc, "message", None) or str(exc)
        return templates.TemplateResponse(
            request, "error.html", {"message": message, "status": status}, status_code=status)
    return handler


def create_app(db_path=None):
    @asynccontextmanager
    async def lifespan(app):
        conn = db.get_conn(app.state.db_path)
        try:
            db.init_db(conn)
        finally:
            conn.close()
        yield

    app = FastAPI(title="IncidentHub", lifespan=lifespan)
    app.state.db_path = db_path

    @app.get("/health")
    def health():
        return {"status": "ok"}

    for module in (incidents, services, participants, updates, actions, postmortem, metrics):
        app.include_router(module.router)
    app.add_exception_handler(ValidationError, _error_page(400))
    app.add_exception_handler(NotFoundError, _error_page(404))
    app.add_exception_handler(ConflictError, _error_page(409))
    return app


app = create_app()
