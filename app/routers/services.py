"""Routes: GET/POST /services."""
from fastapi import APIRouter, Depends, Form, Request

from app.routers import get_db, redirect, templates
from app.services import catalog

router = APIRouter()


@router.get("/services")
def list_page(request: Request, conn=Depends(get_db)):
    return templates.TemplateResponse(request, "services.html",
                                      {"services": catalog.list_services(conn)})


@router.post("/services")
def create(name: str = Form(""), conn=Depends(get_db)):
    catalog.create_service(conn, name)
    return redirect("/services")
