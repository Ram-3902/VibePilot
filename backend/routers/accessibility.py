"""
VibePilot — Accessibility API Router
Endpoints for accessible route finding and real-time captioning.
"""

from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional
from ..services.accessibility import (
    find_accessible_route, get_all_locations,
    get_captioning_feed, STADIUM_NODES
)

router = APIRouter(prefix="/api/accessibility", tags=["Accessibility & Inclusion"])


class RouteRequest(BaseModel):
    origin: str
    destination: str
    wheelchair: bool = True


@router.get("/locations")
async def list_locations():
    """Returns all stadium locations grouped by type (gates, zones, facilities)."""
    return get_all_locations()


@router.get("/locations/{location_id}")
async def get_location(location_id: str):
    """Returns details for a specific location."""
    location_id = location_id.upper()
    if location_id in STADIUM_NODES:
        return {"id": location_id, **STADIUM_NODES[location_id]}
    return {"error": f"Location '{location_id}' not found", "valid_locations": list(STADIUM_NODES.keys())}


@router.post("/route")
async def compute_route(request: RouteRequest):
    """
    Computes the optimal route between two stadium locations.
    When wheelchair=True, filters for step-free/wheelchair-friendly paths only.
    Uses Dijkstra's algorithm on the stadium accessibility graph.
    """
    result = find_accessible_route(
        origin=request.origin.upper(),
        destination=request.destination.upper(),
        wheelchair=request.wheelchair
    )
    return result


@router.get("/captioning")
async def get_captions(last_id: int = 0):
    """
    Returns captioned announcements for deaf/hard-of-hearing fans.
    Converts audio stadium announcements to visual text directives.
    Pass last_id to get only new announcements since that ID.
    """
    return get_captioning_feed(last_id=last_id)
