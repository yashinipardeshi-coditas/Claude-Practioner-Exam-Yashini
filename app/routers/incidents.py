"""Routes: GET /, POST /incidents, GET /incidents/{id}, POST /incidents/{id}/status."""
from fastapi import APIRouter, Depends, Form, Request

from app import db, rules
from app.routers import get_db, parse_id, redirect, templates
from app.services import actions, catalog, incidents, participants, postmortems, timeline, updates

router = APIRouter()


@router.get("/")
def index(request: Request, status: str = "", severity: str = "", conn=Depends(get_db)):
    rows = incidents.list_incidents(conn, status or None, severity or None, db.utcnow())
    return templates.TemplateResponse(request, "incidents_list.html", {
        "incidents": rows, "services": catalog.list_services(conn),
        "statuses": rules.STATUSES, "severities": rules.SEVERITIES,
        "f_status": status, "f_severity": severity})


@router.post("/incidents")
def create(title: str = Form(""), description: str = Form(""), severity: str = Form(""),
           service_id: str = Form(""), actor: str = Form(""), conn=Depends(get_db)):
    iid = incidents.create_incident(conn, title, description, severity,
                                    parse_id(service_id, "service_id"), actor, db.utcnow())
    return redirect(f"/incidents/{iid}")


@router.get("/incidents/{incident_id}")
def detail(request: Request, incident_id: int, conn=Depends(get_db)):
    inc = incidents.get_incident(conn, incident_id)
    overdue = rules.is_overdue(inc["severity"], inc["status"],
                               db.from_iso(inc["last_update_at"]), db.utcnow())
    return templates.TemplateResponse(request, "incident_detail.html", {
        "inc": inc, "overdue": overdue,
        "timeline": timeline.list_entries(conn, incident_id),
        "participants": participants.list_participants(conn, incident_id),
        "updates": updates.list_updates(conn, incident_id),
        "actions": actions.list_actions(conn, incident_id),
        "counts": actions.count_actions(conn, incident_id),
        "postmortem": postmortems.get_postmortem(conn, incident_id),
        "statuses": rules.STATUSES, "roles": rules.ROLES,
        "allowed": [s for s in rules.STATUSES if rules.can_transition(inc["status"], s)]})


@router.post("/incidents/{incident_id}/status")
def change_status(incident_id: int, status: str = Form(""), actor: str = Form(""),
                  conn=Depends(get_db)):
    incidents.change_status(conn, incident_id, status, actor, db.utcnow())
    return redirect(f"/incidents/{incident_id}")
