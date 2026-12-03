"""Routes: POST /incidents/{id}/actions, POST /actions/{id}/toggle."""
from fastapi import APIRouter, Depends, Form

from app import db
from app.routers import get_db, redirect
from app.services import actions

router = APIRouter()


@router.post("/incidents/{incident_id}/actions")
def add(incident_id: int, description: str = Form(""), owner: str = Form(""),
        due: str = Form(""), actor: str = Form(""), conn=Depends(get_db)):
    actions.add_action(conn, incident_id, description, owner, due, actor, db.utcnow())
    return redirect(f"/incidents/{incident_id}")


@router.post("/actions/{action_id}/toggle")
def toggle(action_id: int, actor: str = Form(""), conn=Depends(get_db)):
    incident_id = actions.toggle_action(conn, action_id, actor, db.utcnow())
    return redirect(f"/incidents/{incident_id}")
