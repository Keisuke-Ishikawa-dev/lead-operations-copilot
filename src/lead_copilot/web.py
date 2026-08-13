from __future__ import annotations
import os
from pathlib import Path
import uvicorn
from fastapi import FastAPI,HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from .models import ApprovalIn,LeadIn
from .sample import seed
from .store import Store

def create_app(path:str|None=None,auto_seed:bool=True)->FastAPI:
    store=Store(path or os.getenv("LEAD_DB","data/leads.db"));app=FastAPI(title="Lead Operations Copilot",version="0.1.0");app.state.store=store
    if auto_seed:seed(store)
    static=Path(__file__).parent/"static";app.mount("/static",StaticFiles(directory=static),name="static")
    @app.get("/")
    async def index():return FileResponse(static/"index.html")
    @app.get("/favicon.ico",include_in_schema=False)
    async def favicon():return FileResponse(static/"favicon.svg",media_type="image/svg+xml")
    @app.get("/health")
    async def health():return {"status":"ok"}
    @app.get("/api/leads")
    async def leads():return store.list()
    @app.get("/api/leads/{lead_id}")
    async def lead(lead_id:str):
        try:return store.get(lead_id)
        except KeyError as exc:raise HTTPException(404,"Lead not found") from exc
    @app.post("/api/leads",status_code=202)
    async def ingest(payload:LeadIn):
        lead,created,reason=store.ingest(payload.model_dump());return {"accepted":created,"reason":reason,"lead":lead}
    @app.post("/api/leads/{lead_id}/approval")
    async def approval(lead_id:str,payload:ApprovalIn):
        try:return store.approve(lead_id,payload.decision,payload.reviewer,payload.note)
        except KeyError as exc:raise HTTPException(404,"Lead not found") from exc
    @app.post("/api/leads/{lead_id}/crm-sync")
    async def crm_sync(lead_id:str):
        try:return store.sync_crm(lead_id)
        except KeyError as exc:raise HTTPException(404,"Lead not found") from exc
        except PermissionError as exc:raise HTTPException(409,str(exc)) from exc
    return app

app=create_app()
def main():uvicorn.run("lead_copilot.web:app",host="0.0.0.0",port=8090)
