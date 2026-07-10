"""
VibePilot — Stadium Zone & Gate Binary Search Engine
Optimized O(log n) lookup for stadium zones and gate statuses from pre-sorted lists.
"""

from typing import List, Dict, Optional


# ─── Pre-sorted Stadium Data ─────────────────────────────────────────────────
# INVARIANT: All lists MUST be pre-sorted by 'id' for binary search validity.

STADIUM_ZONES: List[Dict] = sorted([
    {"id": "Z-A1", "name": "North Stand - Lower", "max_capacity": 10000, "current_occupancy": 8500, "entry_gates": ["G-A", "G-B"], "amenities": ["food_court", "restrooms", "first_aid"], "accessibility": True},
    {"id": "Z-A2", "name": "North Stand - Upper", "max_capacity": 10000, "current_occupancy": 7200, "entry_gates": ["G-A", "G-B"], "amenities": ["food_court", "restrooms"], "accessibility": False},
    {"id": "Z-B1", "name": "East Stand - Lower", "max_capacity": 10000, "current_occupancy": 9200, "entry_gates": ["G-C", "G-D"], "amenities": ["food_court", "restrooms", "first_aid", "prayer_room"], "accessibility": True},
    {"id": "Z-B2", "name": "East Stand - Upper", "max_capacity": 10000, "current_occupancy": 4100, "entry_gates": ["G-C", "G-D"], "amenities": ["food_court", "restrooms"], "accessibility": True},
    {"id": "Z-C1", "name": "South Stand - Lower", "max_capacity": 10000, "current_occupancy": 8800, "entry_gates": ["G-E", "G-F"], "amenities": ["food_court", "restrooms", "merchandise"], "accessibility": True},
    {"id": "Z-C2", "name": "South Stand - Upper", "max_capacity": 10000, "current_occupancy": 3200, "entry_gates": ["G-E", "G-F"], "amenities": ["food_court", "restrooms"], "accessibility": False},
    {"id": "Z-D1", "name": "West Stand - Lower", "max_capacity": 10000, "current_occupancy": 6500, "entry_gates": ["G-G", "G-H"], "amenities": ["food_court", "restrooms", "vip_lounge"], "accessibility": True},
    {"id": "Z-D2", "name": "West Stand - Upper", "max_capacity": 10000, "current_occupancy": 9500, "entry_gates": ["G-G", "G-H"], "amenities": ["food_court", "restrooms"], "accessibility": True},
    {"id": "Z-E1", "name": "Corner NE - Lower", "max_capacity": 10000, "current_occupancy": 2800, "entry_gates": ["G-B", "G-C"], "amenities": ["restrooms"], "accessibility": True},
    {"id": "Z-E2", "name": "Corner SE - Lower", "max_capacity": 10000, "current_occupancy": 7800, "entry_gates": ["G-D", "G-E"], "amenities": ["restrooms", "food_court"], "accessibility": True},
    {"id": "Z-F1", "name": "Corner SW - Lower", "max_capacity": 10000, "current_occupancy": 9100, "entry_gates": ["G-F", "G-G"], "amenities": ["restrooms", "first_aid"], "accessibility": True},
    {"id": "Z-F2", "name": "Corner NW - Lower", "max_capacity": 10000, "current_occupancy": 5500, "entry_gates": ["G-H", "G-A"], "amenities": ["restrooms", "merchandise"], "accessibility": True},
], key=lambda z: z["id"])


STADIUM_GATES: List[Dict] = sorted([
    {"id": "G-A", "name": "Gate A - North Main", "status": "open", "throughput_per_min": 120, "current_queue": 340, "accessibility": True, "metro_link": True},
    {"id": "G-B", "name": "Gate B - North East", "status": "open", "throughput_per_min": 100, "current_queue": 180, "accessibility": True, "metro_link": False},
    {"id": "G-C", "name": "Gate C - East Main", "status": "restricted", "throughput_per_min": 60, "current_queue": 890, "accessibility": True, "metro_link": True},
    {"id": "G-D", "name": "Gate D - East South", "status": "open", "throughput_per_min": 110, "current_queue": 95, "accessibility": True, "metro_link": False},
    {"id": "G-E", "name": "Gate E - South Main", "status": "open", "throughput_per_min": 115, "current_queue": 420, "accessibility": False, "metro_link": True},
    {"id": "G-F", "name": "Gate F - South West", "status": "closed", "throughput_per_min": 0, "current_queue": 0, "accessibility": True, "metro_link": False},
    {"id": "G-G", "name": "Gate G - West Main", "status": "open", "throughput_per_min": 130, "current_queue": 210, "accessibility": True, "metro_link": True},
    {"id": "G-H", "name": "Gate H - West North", "status": "open", "throughput_per_min": 105, "current_queue": 150, "accessibility": True, "metro_link": False},
], key=lambda g: g["id"])


def find_stadium_zone(zones: List[Dict], target_zone_id: str) -> Optional[Dict]:
    """
    Optimized search for stadium zones using Binary Search.
    Pre-condition: 'zones' list must be pre-sorted by 'id'.
    Efficiency: O(log n)
    
    Args:
        zones: Pre-sorted list of zone dictionaries.
        target_zone_id: The zone ID to search for.
    
    Returns:
        The zone dict if found, None otherwise.
    """
    low = 0
    high = len(zones) - 1

    while low <= high:
        mid = (low + high) // 2
        if zones[mid]["id"] == target_zone_id:
            return zones[mid]
        elif zones[mid]["id"] < target_zone_id:
            low = mid + 1
        else:
            high = mid - 1

    return None


def find_gate_status(gates: List[Dict], target_gate_id: str) -> Optional[Dict]:
    """
    Optimized search for gate status using Binary Search.
    Pre-condition: 'gates' list must be pre-sorted by 'id'.
    Efficiency: O(log n)
    
    Args:
        gates: Pre-sorted list of gate dictionaries.
        target_gate_id: The gate ID to search for.
    
    Returns:
        The gate dict if found, None otherwise.
    """
    low = 0
    high = len(gates) - 1

    while low <= high:
        mid = (low + high) // 2
        if gates[mid]["id"] == target_gate_id:
            return gates[mid]
        elif gates[mid]["id"] < target_gate_id:
            low = mid + 1
        else:
            high = mid - 1

    return None


def get_all_zones() -> List[Dict]:
    """Returns all stadium zones with computed occupancy percentages."""
    enriched = []
    for zone in STADIUM_ZONES:
        z = dict(zone)
        z["occupancy_pct"] = round((z["current_occupancy"] / z["max_capacity"]) * 100, 1)
        z["risk_level"] = _compute_risk_level(z["occupancy_pct"])
        enriched.append(z)
    return enriched


def get_all_gates() -> List[Dict]:
    """Returns all stadium gates with computed wait time estimates."""
    enriched = []
    for gate in STADIUM_GATES:
        g = dict(gate)
        if g["throughput_per_min"] > 0:
            g["estimated_wait_min"] = round(g["current_queue"] / g["throughput_per_min"], 1)
        else:
            g["estimated_wait_min"] = -1  # Gate closed
        enriched.append(g)
    return enriched


def update_zone_occupancy(zone_id: str, new_occupancy: int) -> Optional[Dict]:
    """Updates a zone's occupancy. Used by Firebase sim for real-time updates."""
    for zone in STADIUM_ZONES:
        if zone["id"] == zone_id:
            zone["current_occupancy"] = min(new_occupancy, zone["max_capacity"])
            return zone
    return None


def update_gate_status(gate_id: str, new_status: str, new_queue: int = None) -> Optional[Dict]:
    """Updates a gate's status. Used by Firebase sim for real-time updates."""
    for gate in STADIUM_GATES:
        if gate["id"] == gate_id:
            gate["status"] = new_status
            if new_queue is not None:
                gate["current_queue"] = new_queue
            if new_status == "closed":
                gate["throughput_per_min"] = 0
                gate["current_queue"] = 0
            return gate
    return None


def _compute_risk_level(occupancy_pct: float) -> str:
    """Classifies risk level based on occupancy percentage."""
    if occupancy_pct >= 90:
        return "critical"
    elif occupancy_pct >= 80:
        return "warning"
    elif occupancy_pct >= 60:
        return "elevated"
    else:
        return "normal"


def find_diversion_targets(zones: List[Dict], exclude_zone_id: str) -> List[Dict]:
    """
    Finds the best diversion target zones (lowest occupancy, accessible).
    Uses a single pass O(n) since we need to compare all zones.
    """
    candidates = []
    for zone in zones:
        if zone["id"] == exclude_zone_id:
            continue
        pct = (zone["current_occupancy"] / zone["max_capacity"]) * 100
        if pct < 70 and zone.get("accessibility", False):
            candidates.append({
                "id": zone["id"],
                "name": zone["name"],
                "occupancy_pct": round(pct, 1),
                "available_capacity": zone["max_capacity"] - zone["current_occupancy"],
                "entry_gates": zone["entry_gates"]
            })
    # Sort by lowest occupancy first
    candidates.sort(key=lambda c: c["occupancy_pct"])
    return candidates[:3]  # Return top 3 diversion targets
