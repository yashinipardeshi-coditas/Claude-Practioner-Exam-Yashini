"""Route: GET /metrics."""
from fastapi import APIRouter, Depends, Request

from app import db, metrics
from app.routers import get_db, templates

router = APIRouter()


@router.get("/metrics")
def page(request: Request, conn=Depends(get_db)):
    return templates.TemplateResponse(request, "metrics.html",
                                      {"m": metrics.compute_metrics(conn, db.utcnow())})
