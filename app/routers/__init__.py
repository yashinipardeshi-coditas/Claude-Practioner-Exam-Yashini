"""Thin HTTP handlers and shared helpers (DB dependency, templates, redirects)."""
from pathlib import Path

from fastapi import Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from app import db
from app.errors import ValidationError

templates = Jinja2Templates(directory=str(Path(__file__).resolve().parent.parent / "templates"))


def get_db(request: Request):
    conn = db.get_conn(request.app.state.db_path)
    try:
        yield conn
    finally:
        conn.close()


def redirect(url):
    return RedirectResponse(url, status_code=303)


def parse_id(value, field):
    try:
        return int(value)
    except (TypeError, ValueError):
        raise ValidationError(f"Invalid {field.replace('_', ' ')}.", field)
