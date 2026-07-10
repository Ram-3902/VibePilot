"""
VibePilot — Simulated Firebase Realtime Database
In-memory state store with Server-Sent Events (SSE) for real-time sync.
Simulates Firebase Realtime Database for state sync between volunteers and command center.
"""

import asyncio
import json
import time
from typing import Dict, List, Optional, Callable
from datetime import datetime
from .zone_search import get_all_zones, get_all_gates, update_zone_occupancy, update_gate_status


# ─── In-Memory State Store ────────────────────────────────────────────────────

class FirebaseSimulator:
    """
    Simulates Firebase Realtime Database with in-memory state and event broadcasting.
    Supports real-time sync via SSE (Server-Sent Events).
    """
    
    def __init__(self):
        self._state: Dict = {
            "zones": {},
            "gates": {},
            "alerts": [],
            "volunteers": {},
            "announcements": [],
            "last_updated": None
        }
        self._listeners: List[asyncio.Queue] = []
        self._event_log: List[Dict] = []
        self._initialized = False
    
    def initialize(self):
        """Initialize state from current zone/gate data."""
        if self._initialized:
            return
        
        zones = get_all_zones()
        gates = get_all_gates()
        
        self._state["zones"] = {z["id"]: z for z in zones}
        self._state["gates"] = {g["id"]: g for g in gates}
        self._state["volunteers"] = {
            "V-001": {"name": "Alex", "zone": "Z-A1", "status": "active", "role": "crowd_control"},
            "V-002": {"name": "Maria", "zone": "Z-B1", "status": "active", "role": "translation"},
            "V-003": {"name": "Youssef", "zone": "Z-C1", "status": "active", "role": "accessibility"},
            "V-004": {"name": "Priya", "zone": "Z-D1", "status": "break", "role": "first_aid"},
            "V-005": {"name": "Carlos", "zone": "Z-E1", "status": "active", "role": "crowd_control"},
            "V-006": {"name": "Fatima", "zone": "Z-F1", "status": "active", "role": "translation"},
        }
        self._state["last_updated"] = datetime.utcnow().isoformat() + "Z"
        self._initialized = True
        
        self._log_event("system", "Firebase simulator initialized", {
            "zones": len(zones),
            "gates": len(gates),
            "volunteers": len(self._state["volunteers"])
        })
    
    def get_state(self) -> Dict:
        """Returns the full current state snapshot."""
        self.initialize()
        return {
            **self._state,
            "last_updated": datetime.utcnow().isoformat() + "Z"
        }
    
    def get_path(self, path: str) -> Optional[Dict]:
        """Gets a value at a specific path (e.g., 'zones/Z-A1')."""
        self.initialize()
        parts = path.strip("/").split("/")
        current = self._state
        for part in parts:
            if isinstance(current, dict) and part in current:
                current = current[part]
            else:
                return None
        return current
    
    async def update_state(self, path: str, value: dict) -> Dict:
        """Updates state at a path and broadcasts to all listeners."""
        self.initialize()
        parts = path.strip("/").split("/")
        
        # Navigate to parent
        current = self._state
        for part in parts[:-1]:
            if part not in current:
                current[part] = {}
            current = current[part]
        
        # Set value
        key = parts[-1]
        old_value = current.get(key)
        current[key] = value
        self._state["last_updated"] = datetime.utcnow().isoformat() + "Z"
        
        # Also update underlying zone/gate data if applicable
        if parts[0] == "zones" and len(parts) >= 2:
            zone_id = parts[1]
            if isinstance(value, dict) and "current_occupancy" in value:
                update_zone_occupancy(zone_id, value["current_occupancy"])
        elif parts[0] == "gates" and len(parts) >= 2:
            gate_id = parts[1]
            if isinstance(value, dict) and "status" in value:
                update_gate_status(gate_id, value["status"], value.get("current_queue"))
        
        # Log and broadcast
        event = {
            "type": "state_update",
            "path": path,
            "value": value,
            "old_value": old_value,
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
        self._log_event("update", f"State updated: {path}", event)
        await self._broadcast(event)
        
        return event
    
    async def push_alert(self, alert: Dict) -> Dict:
        """Pushes a new alert to the alerts list."""
        self.initialize()
        alert["id"] = f"ALT-{len(self._state['alerts']) + 1:03d}"
        alert["timestamp"] = datetime.utcnow().isoformat() + "Z"
        alert["acknowledged"] = False
        
        self._state["alerts"].append(alert)
        
        event = {
            "type": "alert",
            "data": alert,
            "timestamp": alert["timestamp"]
        }
        self._log_event("alert", f"Alert: {alert.get('message', 'Unknown')}", event)
        await self._broadcast(event)
        
        return alert
    
    def subscribe(self) -> asyncio.Queue:
        """Creates a new SSE listener queue."""
        queue = asyncio.Queue()
        self._listeners.append(queue)
        return queue
    
    def unsubscribe(self, queue: asyncio.Queue):
        """Removes an SSE listener queue."""
        if queue in self._listeners:
            self._listeners.remove(queue)
    
    async def _broadcast(self, event: Dict):
        """Broadcasts an event to all SSE listeners."""
        dead_listeners = []
        for queue in self._listeners:
            try:
                await queue.put(event)
            except Exception:
                dead_listeners.append(queue)
        
        for dl in dead_listeners:
            self._listeners.remove(dl)
    
    def _log_event(self, event_type: str, message: str, data: Dict = None):
        """Logs an event to the event log."""
        self._event_log.append({
            "type": event_type,
            "message": message,
            "data": data,
            "timestamp": datetime.utcnow().isoformat() + "Z"
        })
        # Keep only last 100 events
        if len(self._event_log) > 100:
            self._event_log = self._event_log[-100:]
    
    def get_event_log(self, limit: int = 50) -> List[Dict]:
        """Returns recent events from the log."""
        return self._event_log[-limit:]
    
    async def simulate_surge(self, zone_id: str, increase: int = 2000):
        """Simulates a crowd surge for testing."""
        self.initialize()
        zone = self._state["zones"].get(zone_id)
        if not zone:
            return {"error": f"Zone {zone_id} not found"}
        
        new_occ = min(zone["current_occupancy"] + increase, zone["max_capacity"])
        zone["current_occupancy"] = new_occ
        zone["occupancy_pct"] = round((new_occ / zone["max_capacity"]) * 100, 1)
        zone["risk_level"] = _compute_risk(zone["occupancy_pct"])
        
        update_zone_occupancy(zone_id, new_occ)
        
        event = {
            "type": "surge_simulation",
            "zone_id": zone_id,
            "new_occupancy": new_occ,
            "occupancy_pct": zone["occupancy_pct"],
            "risk_level": zone["risk_level"],
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
        
        self._log_event("simulation", f"Surge simulated at {zone_id}: +{increase} fans", event)
        await self._broadcast(event)
        
        # Auto-generate alert if critical
        if zone["occupancy_pct"] >= 80:
            await self.push_alert({
                "severity": "critical" if zone["occupancy_pct"] >= 90 else "warning",
                "zone_id": zone_id,
                "message": f"Zone {zone_id} has reached {zone['occupancy_pct']}% capacity after crowd surge.",
                "action_required": True
            })
        
        return event


def _compute_risk(pct: float) -> str:
    if pct >= 90: return "critical"
    if pct >= 80: return "warning"
    if pct >= 60: return "elevated"
    return "normal"


# Singleton instance
firebase_db = FirebaseSimulator()
