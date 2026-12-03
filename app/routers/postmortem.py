"""Routes: GET/POST /incidents/{id}/postmortem."""
from fastapi import APIRouter, Depends, Form, Request

from app import db
from app.errors import ConflictError
from app.routers import get_db, redirect, templates
from app.services import incidents, postmortems

router = APIRouter()


@router.get("/incidents/{incident_id}/postmortem")
def form(request: Request, incident_id: int, conn=Depends(get_db)):
    inc = incidents.get_incident(conn, incident_id)
    if inc["status"] != "resolved":
        raise ConflictError("A postmortem can only be written once the incident is resolved.")
    return templates.TemplateResponse(request, "postmortem.html", {
        "inc": inc, "pm": postmortems.get_postmortem(conn, incident_id)})


@router.post("/incidents/{incident_id}/postmortem")
def save(incident_id: int, summary: str = Form(""), root_cause: str = Form(""),
         impact: str = Form(""), lessons: str = Form(""), actor: str = Form(""),
         conn=Depends(get_db)):
    postmortems.save_postmortem(conn, incident_id, summary, root_cause, impact, lessons,
                                actor, db.utcnow())
    return redirect(f"/incidents/{incident_id}")
