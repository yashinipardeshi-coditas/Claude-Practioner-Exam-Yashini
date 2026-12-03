"""Route: POST /incidents/{id}/participants."""
from fastapi import APIRouter, Depends, Form

from app import db
from app.routers import get_db, redirect
from app.services import participants

router = APIRouter()


@router.post("/incidents/{incident_id}/participants")
def add(incident_id: int, name: str = Form(""), role: str = Form(""), actor: str = Form(""),
        conn=Depends(get_db)):
    participants.add_participant(conn, incident_id, name, role, actor, db.utcnow())
    return redirect(f"/incidents/{incident_id}")
