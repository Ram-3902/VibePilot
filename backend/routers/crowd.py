"""
VibePilot — Crowd Management API Router
Endpoints for zone/gate lookup (binary search), XAI crowd analysis, and telemetry CSV upload.
"""

from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel
from typing import Optional
from ..services.zone_search import (
    find_stadium_zone, find_gate_status,
    get_all_zones, get_all_gates,
    STADIUM_ZONES, STADIUM_GATES
)
from ..services.xai_engine import analyze_telemetry_csv, analyze_live_zones

router = APIRouter(prefix="/api/crowd", tags=["Crowd Management"])


class ZoneLookupResponse(BaseModel):
    zone_id: str
    found: bool
    data: Optional[dict] = None
    search_algorithm: str = "binary_search"
    complexity: str = "O(log n)"


@router.get("/zones")
async def list_all_zones():
    """Returns all stadium zones with current occupancy and risk levels."""
    return {
        "zones": get_all_zones(),
        "total": len(STADIUM_ZONES),
        "data_source": "live_state"
    }


@router.get("/zones/{zone_id}")
async def lookup_zone(zone_id: str):
    """
    Binary search lookup for a specific stadium zone.
    Efficiency: O(log n) on pre-sorted zone list.
    """
    zone_id = zone_id.upper()
    result = find_stadium_zone(STADIUM_ZONES, zone_id)
    
    if result is None:
        raise HTTPException(status_code=404, detail={
            "error": f"Zone '{zone_id}' not found",
            "search_algorithm": "binary_search",
            "complexity": "O(log n)",
            "available_zones": [z["id"] for z in STADIUM_ZONES]
        })
    
    # Enrich with computed fields
    enriched = dict(result)
    enriched["occupancy_pct"] = round((result["current_occupancy"] / result["max_capacity"]) * 100, 1)
    enriched["risk_level"] = _risk_level(enriched["occupancy_pct"])
    
    return {
        "zone_id": zone_id,
        "found": True,
        "data": enriched,
        "search_algorithm": "binary_search",
        "complexity": "O(log n)"
    }


@router.get("/gates")
async def list_all_gates():
    """Returns all stadium gates with current status and queue info."""
    return {
        "gates": get_all_gates(),
        "total": len(STADIUM_GATES),
        "data_source": "live_state"
    }


@router.get("/gates/{gate_id}")
async def lookup_gate(gate_id: str):
    """
    Binary search lookup for a specific stadium gate.
    Efficiency: O(log n) on pre-sorted gate list.
    """
    gate_id = gate_id.upper()
    result = find_gate_status(STADIUM_GATES, gate_id)
    
    if result is None:
        raise HTTPException(status_code=404, detail={
            "error": f"Gate '{gate_id}' not found",
            "search_algorithm": "binary_search",
            "complexity": "O(log n)",
            "available_gates": [g["id"] for g in STADIUM_GATES]
        })
    
    enriched = dict(result)
    if enriched["throughput_per_min"] > 0:
        enriched["estimated_wait_min"] = round(enriched["current_queue"] / enriched["throughput_per_min"], 1)
    else:
        enriched["estimated_wait_min"] = -1
    
    return {
        "gate_id": gate_id,
        "found": True,
        "data": enriched,
        "search_algorithm": "binary_search",
        "complexity": "O(log n)"
    }


@router.post("/analyze")
async def analyze_csv(file: UploadFile = File(...)):
    """
    Upload a stadium telemetry CSV and run XAI reasoning engine.
    CSV Schema: Zone_ID, Current_Occupancy, Max_Capacity, Language_Detected, Special_Assistance_Required
    
    Returns per-zone AI recommendations with full XAI reasoning explanations.
    """
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files are accepted.")
    
    content = await file.read()
    try:
        csv_text = content.decode("utf-8")
    except UnicodeDecodeError:
        csv_text = content.decode("latin-1")
    
    result = analyze_telemetry_csv(csv_text)
    result["source_file"] = file.filename
    
    return result


@router.get("/analyze/live")
async def analyze_live():
    """Runs XAI reasoning engine on current live zone data."""
    return analyze_live_zones()


def _risk_level(pct: float) -> str:
    if pct >= 90: return "critical"
    if pct >= 80: return "warning"
    if pct >= 60: return "elevated"
    return "normal"
