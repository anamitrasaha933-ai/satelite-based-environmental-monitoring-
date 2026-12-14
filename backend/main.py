"""FastAPI backend exposing TerraPulse EO satellite monitoring endpoints."""

from __future__ import annotations
from dataclasses import asdict
from pathlib import Path
import json
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from backend.gee_engine import compute_environmental_delta
from backend.severity_scorer import calculate_severity
from backend.gemini_reporter import generate_incident_brief

load_dotenv()

app = FastAPI(
    title="TerraPulse EO API",
    description="All-weather Sentinel-2 + Sentinel-1 SAR environmental change detection API.",
    version="1.0.0",
)

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "cached_aois"


class ScanRequest(BaseModel):
    region_name: str = Field(..., examples=["East Kolkata Wetlands"])
    coordinates: list = Field(..., description="GeoJSON polygon ring coordinates")
    t1_start: str = "2021-11-01"
    t1_end: str = "2021-12-31"
    t2_start: str = "2026-11-01"
    t2_end: str = "2026-12-31"
    area_hectares: float = 14.5
    protected_zone: bool = True


@app.get("/health")
def health_check() -> dict:
    return {"status": "ok", "service": "terra-pulse-eo"}


@app.get("/hotspots/{region_key}")
def get_cached_hotspots(region_key: str) -> dict:
    mapping = {
        "ekw": DATA_DIR / "ekw_2021_2026.geojson",
        "sundarbans": DATA_DIR / "sundarbans_erosion.geojson",
    }
    path = mapping.get(region_key.lower())
    if not path or not path.exists():
        raise HTTPException(status_code=404, detail="Region key not found. Use 'ekw' or 'sundarbans'.")
    return json.loads(path.read_text(encoding="utf-8"))


@app.post("/scan")
def run_environmental_scan(req: ScanRequest) -> dict:
    metrics = compute_environmental_delta(
        coords=req.coordinates,
        t1_range=(req.t1_start, req.t1_end),
        t2_range=(req.t2_start, req.t2_end),
    )
    severity = asdict(
        calculate_severity(
            ndvi_change=metrics["ndvi_change"],
            ndbi_change=metrics["ndbi_change"],
            mndwi_change=metrics["mndwi_change"],
            sar_vh_change_db=metrics["sar_vh_change_db"],
            area_hectares=req.area_hectares,
            protected_zone=req.protected_zone,
        )
    )
    brief = generate_incident_brief(req.region_name, metrics, severity)
    return {
        "region_name": req.region_name,
        "metrics": metrics,
        "severity": severity,
        "incident_brief": brief,
    }
