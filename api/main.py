"""Wayam Accelerators Backend — FastAPI app. Sanchay is mounted here as a module."""

from fastapi import FastAPI
from wayam_sanchay.api import router as sanchay_router

from core.api import router as core_router

app = FastAPI(title="Wayam Accelerators Backend")
app.include_router(core_router)
app.include_router(sanchay_router)

HEALTH_MODULES = ["sanchay"]


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "modules": HEALTH_MODULES}
