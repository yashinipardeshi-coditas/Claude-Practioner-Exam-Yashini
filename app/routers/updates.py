"""Route: POST /incidents/{id}/updates."""
from fastapi import APIRouter, Depends, Form

from app import db
from app.routers import get_db, redirect
from app.services import updates

router = APIRouter()


@router.post("/incidents/{incident_id}/updates")
def post(incident_id: int, author: str = Form(""), message: str = Form(""),
         conn=Depends(get_db)):
    updates.post_update(conn, incident_id, author, message, db.utcnow())
    return redirect(f"/incidents/{incident_id}")
