from __future__ import annotations
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.core.config import settings
from app.graph.state import InvestigationRequest
from app.graph.workflow import run_investigation

app = FastAPI(title=settings.app_name)

# Static + templates
app.mount("/static", StaticFiles(directory="app/web/static"), name="static")
templates = Jinja2Templates(directory="app/web/templates")


@app.get("/")
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/health")
def health():
    return {"status": "ok", "service": settings.app_name}


@app.post("/investigate")
def investigate(req: InvestigationRequest):
    report = run_investigation(req)
    return report.model_dump()
