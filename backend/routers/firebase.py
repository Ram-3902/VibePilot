"""
VibePilot — Firebase Simulation API Router
Endpoints for simulated Firebase Realtime Database with SSE streaming.
"""

import asyncio
import json
from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional, Dict, Any
from ..services.firebase_sim import firebase_db

router = APIRouter(prefix="/api/firebase", tags=["Firebase Realtime Sync"])


class StateUpdateRequest(BaseModel):
    path: str
    value: Dict[str, Any]


class AlertRequest(BaseModel):
    severity: str = "warning"  # info, warning, critical
    zone_id: Optional[str] = None
    message: str
    action_required: bool = False


class SurgeRequest(BaseModel):
    zone_id: str
    increase: int = 2000


@router.get("/state")
async def get_full_state():
    """Returns the full current state snapshot from simulated Firebase."""
    return firebase_db.get_state()


@router.get("/state/{path:path}")
async def get_state_path(path: str):
    """Gets a value at a specific Firebase path (e.g., 'zones/Z-A1')."""
    result = firebase_db.get_path(path)
    if result is None:
        return {"error": f"Path '{path}' not found", "path": path}
    return {"path": path, "value": result}


@router.post("/update")
async def update_state(request: StateUpdateRequest):
    """Pushes a state change to simulated Firebase and broadcasts to SSE listeners."""
    result = await firebase_db.update_state(request.path, request.value)
    return result


@router.post("/alert")
async def push_alert(request: AlertRequest):
    """Pushes a new alert to the Firebase alerts list."""
    alert = await firebase_db.push_alert({
        "severity": request.severity,
        "zone_id": request.zone_id,
        "message": request.message,
        "action_required": request.action_required
    })
    return alert


@router.post("/simulate/surge")
async def simulate_surge(request: SurgeRequest):
    """Simulates a crowd surge at a specific zone for testing."""
    result = await firebase_db.simulate_surge(request.zone_id, request.increase)
    return result


@router.get("/events")
async def get_event_log(limit: int = 50):
    """Returns the recent event log."""
    return {
        "events": firebase_db.get_event_log(limit),
        "total": len(firebase_db.get_event_log(limit))
    }


@router.get("/stream")
async def sse_stream(request: Request):
    """
    Server-Sent Events (SSE) endpoint for real-time state updates.
    Simulates Firebase Realtime Database listeners.
    
    Connect via EventSource in the browser:
        const es = new EventSource('/api/firebase/stream');
        es.onmessage = (e) => console.log(JSON.parse(e.data));
    """
    queue = firebase_db.subscribe()
    
    async def event_generator():
        try:
            # Send initial state
            state = firebase_db.get_state()
            yield f"event: init\ndata: {json.dumps(state)}\n\n"
            
            while True:
                # Check if client disconnected
                if await request.is_disconnected():
                    break
                
                try:
                    event = await asyncio.wait_for(queue.get(), timeout=30.0)
                    yield f"event: update\ndata: {json.dumps(event)}\n\n"
                except asyncio.TimeoutError:
                    # Send keepalive
                    yield f"event: ping\ndata: {json.dumps({'type': 'keepalive'})}\n\n"
        finally:
            firebase_db.unsubscribe(queue)
    
    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )
