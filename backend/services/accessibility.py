"""
VibePilot — Accessibility & Inclusion Routing Engine
Provides step-free/wheelchair-friendly route finding and real-time captioning simulation.
Uses graph-based pathfinding with dynamic accessibility filtering.
"""

from typing import List, Dict, Optional, Tuple
from collections import defaultdict
import heapq
from datetime import datetime


# ─── Stadium Accessibility Graph ─────────────────────────────────────────────
# Nodes represent locations (gates, zones, facilities)
# Edges represent paths with accessibility metadata

STADIUM_NODES = {
    "G-A": {"name": "Gate A - North Main", "type": "gate", "floor": 0, "x": 50, "y": 5, "accessible": True},
    "G-B": {"name": "Gate B - North East", "type": "gate", "floor": 0, "x": 80, "y": 15, "accessible": True},
    "G-C": {"name": "Gate C - East Main", "type": "gate", "floor": 0, "x": 95, "y": 50, "accessible": True},
    "G-D": {"name": "Gate D - East South", "type": "gate", "floor": 0, "x": 80, "y": 85, "accessible": True},
    "G-E": {"name": "Gate E - South Main", "type": "gate", "floor": 0, "x": 50, "y": 95, "accessible": False},
    "G-F": {"name": "Gate F - South West", "type": "gate", "floor": 0, "x": 20, "y": 85, "accessible": True},
    "G-G": {"name": "Gate G - West Main", "type": "gate", "floor": 0, "x": 5, "y": 50, "accessible": True},
    "G-H": {"name": "Gate H - West North", "type": "gate", "floor": 0, "x": 20, "y": 15, "accessible": True},
    
    "CON-N": {"name": "North Concourse", "type": "concourse", "floor": 0, "x": 50, "y": 20, "accessible": True},
    "CON-E": {"name": "East Concourse", "type": "concourse", "floor": 0, "x": 80, "y": 50, "accessible": True},
    "CON-S": {"name": "South Concourse", "type": "concourse", "floor": 0, "x": 50, "y": 80, "accessible": True},
    "CON-W": {"name": "West Concourse", "type": "concourse", "floor": 0, "x": 20, "y": 50, "accessible": True},
    
    "Z-A1": {"name": "North Stand - Lower", "type": "zone", "floor": 0, "x": 50, "y": 15, "accessible": True},
    "Z-A2": {"name": "North Stand - Upper", "type": "zone", "floor": 1, "x": 50, "y": 12, "accessible": False},
    "Z-B1": {"name": "East Stand - Lower", "type": "zone", "floor": 0, "x": 85, "y": 50, "accessible": True},
    "Z-B2": {"name": "East Stand - Upper", "type": "zone", "floor": 1, "x": 88, "y": 50, "accessible": True},
    "Z-C1": {"name": "South Stand - Lower", "type": "zone", "floor": 0, "x": 50, "y": 85, "accessible": True},
    "Z-C2": {"name": "South Stand - Upper", "type": "zone", "floor": 1, "x": 50, "y": 88, "accessible": False},
    "Z-D1": {"name": "West Stand - Lower", "type": "zone", "floor": 0, "x": 15, "y": 50, "accessible": True},
    "Z-D2": {"name": "West Stand - Upper", "type": "zone", "floor": 1, "x": 12, "y": 50, "accessible": True},
    
    "FA-N": {"name": "North First Aid", "type": "first_aid", "floor": 0, "x": 45, "y": 22, "accessible": True},
    "FA-S": {"name": "South First Aid", "type": "first_aid", "floor": 0, "x": 55, "y": 78, "accessible": True},
    "RR-N": {"name": "North Restrooms", "type": "restroom", "floor": 0, "x": 55, "y": 22, "accessible": True},
    "RR-E": {"name": "East Restrooms", "type": "restroom", "floor": 0, "x": 78, "y": 45, "accessible": True},
    "RR-S": {"name": "South Restrooms", "type": "restroom", "floor": 0, "x": 45, "y": 78, "accessible": True},
    "RR-W": {"name": "West Restrooms", "type": "restroom", "floor": 0, "x": 22, "y": 55, "accessible": True},
    "FC-N": {"name": "North Food Court", "type": "food", "floor": 0, "x": 40, "y": 25, "accessible": True},
    "FC-E": {"name": "East Food Court", "type": "food", "floor": 0, "x": 75, "y": 40, "accessible": True},
    "FC-S": {"name": "South Food Court", "type": "food", "floor": 0, "x": 60, "y": 75, "accessible": True},
    "FC-W": {"name": "West Food Court", "type": "food", "floor": 0, "x": 25, "y": 60, "accessible": True},
    
    "ELEV-N": {"name": "North Elevator", "type": "elevator", "floor": 0, "x": 48, "y": 18, "accessible": True},
    "ELEV-E": {"name": "East Elevator", "type": "elevator", "floor": 0, "x": 82, "y": 48, "accessible": True},
    "ELEV-S": {"name": "South Elevator", "type": "elevator", "floor": 0, "x": 52, "y": 82, "accessible": True},
    "ELEV-W": {"name": "West Elevator", "type": "elevator", "floor": 0, "x": 18, "y": 52, "accessible": True},
}

# Edges: (from, to, distance_meters, path_type, accessible)
# path_type: "ramp", "stairs", "elevator", "flat", "escalator"
STADIUM_EDGES = [
    # Gate to Concourse connections
    ("G-A", "CON-N", 80, "flat", True),
    ("G-B", "CON-N", 100, "flat", True),
    ("G-B", "CON-E", 120, "flat", True),
    ("G-C", "CON-E", 80, "flat", True),
    ("G-D", "CON-E", 100, "flat", True),
    ("G-D", "CON-S", 120, "flat", True),
    ("G-E", "CON-S", 80, "stairs", False),  # NOT accessible - stairs only
    ("G-F", "CON-S", 100, "flat", True),
    ("G-F", "CON-W", 120, "ramp", True),
    ("G-G", "CON-W", 80, "flat", True),
    ("G-H", "CON-W", 100, "flat", True),
    ("G-H", "CON-N", 120, "flat", True),
    
    # Concourse to Zone connections (lower level)
    ("CON-N", "Z-A1", 50, "flat", True),
    ("CON-E", "Z-B1", 50, "flat", True),
    ("CON-S", "Z-C1", 50, "flat", True),
    ("CON-W", "Z-D1", 50, "flat", True),
    
    # Lower to Upper level connections
    ("Z-A1", "Z-A2", 30, "stairs", False),  # Stairs only - NOT accessible
    ("Z-B1", "Z-B2", 30, "elevator", True),  # Elevator available
    ("Z-C1", "Z-C2", 30, "stairs", False),  # Stairs only - NOT accessible
    ("Z-D1", "Z-D2", 30, "elevator", True),  # Elevator available
    
    # Elevator connections
    ("CON-N", "ELEV-N", 20, "flat", True),
    ("ELEV-N", "Z-A2", 25, "elevator", True),
    ("CON-E", "ELEV-E", 20, "flat", True),
    ("ELEV-E", "Z-B2", 25, "elevator", True),
    ("CON-S", "ELEV-S", 20, "flat", True),
    ("ELEV-S", "Z-C2", 35, "elevator", True),  # Longer route but accessible
    ("CON-W", "ELEV-W", 20, "flat", True),
    ("ELEV-W", "Z-D2", 25, "elevator", True),
    
    # Concourse cross-connections
    ("CON-N", "CON-E", 200, "flat", True),
    ("CON-E", "CON-S", 200, "flat", True),
    ("CON-S", "CON-W", 200, "flat", True),
    ("CON-W", "CON-N", 200, "flat", True),
    
    # Facilities connections
    ("CON-N", "FA-N", 30, "flat", True),
    ("CON-S", "FA-S", 30, "flat", True),
    ("CON-N", "RR-N", 25, "flat", True),
    ("CON-E", "RR-E", 25, "flat", True),
    ("CON-S", "RR-S", 25, "flat", True),
    ("CON-W", "RR-W", 25, "flat", True),
    ("CON-N", "FC-N", 40, "flat", True),
    ("CON-E", "FC-E", 40, "flat", True),
    ("CON-S", "FC-S", 40, "flat", True),
    ("CON-W", "FC-W", 40, "flat", True),
]


def build_adjacency_graph(accessible_only: bool = False) -> Dict[str, List[Tuple]]:
    """
    Builds a weighted adjacency graph from stadium edges.
    If accessible_only=True, filters out non-accessible paths (stairs, escalators).
    """
    graph = defaultdict(list)
    
    for frm, to, distance, path_type, accessible in STADIUM_EDGES:
        if accessible_only and not accessible:
            continue
        graph[frm].append((to, distance, path_type))
        graph[to].append((frm, distance, path_type))  # Bidirectional
    
    return graph


def find_accessible_route(origin: str, destination: str, wheelchair: bool = True) -> Dict:
    """
    Finds the optimal route between two stadium locations.
    When wheelchair=True, filters for step-free/wheelchair-friendly paths only.
    Uses Dijkstra's algorithm for shortest path.
    """
    if origin not in STADIUM_NODES:
        return {"error": f"Unknown origin: {origin}", "valid_locations": list(STADIUM_NODES.keys())}
    if destination not in STADIUM_NODES:
        return {"error": f"Unknown destination: {destination}", "valid_locations": list(STADIUM_NODES.keys())}
    
    graph = build_adjacency_graph(accessible_only=wheelchair)
    
    # Dijkstra's algorithm
    distances = {node: float('inf') for node in STADIUM_NODES}
    distances[origin] = 0
    previous = {node: None for node in STADIUM_NODES}
    path_types = {node: None for node in STADIUM_NODES}
    visited = set()
    
    pq = [(0, origin)]
    
    while pq:
        current_dist, current = heapq.heappop(pq)
        
        if current in visited:
            continue
        visited.add(current)
        
        if current == destination:
            break
        
        for neighbor, weight, ptype in graph.get(current, []):
            if neighbor in visited:
                continue
            new_dist = current_dist + weight
            if new_dist < distances[neighbor]:
                distances[neighbor] = new_dist
                previous[neighbor] = current
                path_types[neighbor] = ptype
                heapq.heappush(pq, (new_dist, neighbor))
    
    # Reconstruct path
    if distances[destination] == float('inf'):
        # No accessible route found
        if wheelchair:
            # Try non-accessible route and explain
            alt_result = find_accessible_route(origin, destination, wheelchair=False)
            return {
                "error": "No wheelchair-accessible route found between these locations.",
                "suggestion": "A non-accessible route exists but includes stairs or escalators.",
                "alternative_route": alt_result,
                "accessibility_note": "Please contact venue staff for assistance with alternative accessible routing."
            }
        return {"error": "No route found between these locations."}
    
    path = []
    current = destination
    while current is not None:
        path.append(current)
        current = previous[current]
    path.reverse()
    
    # Build step-by-step directions
    directions = _build_directions(path, path_types)
    
    return {
        "origin": {"id": origin, **STADIUM_NODES[origin]},
        "destination": {"id": destination, **STADIUM_NODES[destination]},
        "total_distance_meters": distances[destination],
        "estimated_walk_time_min": round(distances[destination] / 60, 1),  # ~60m/min walking speed
        "wheelchair_accessible": wheelchair,
        "path": [{"id": p, "name": STADIUM_NODES[p]["name"], "type": STADIUM_NODES[p]["type"]} for p in path],
        "directions": directions,
        "path_coordinates": [{"id": p, "x": STADIUM_NODES[p]["x"], "y": STADIUM_NODES[p]["y"]} for p in path],
        "accessibility_features": _list_accessibility_features(path, path_types),
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }


def _build_directions(path: List[str], path_types: Dict) -> List[Dict]:
    """Builds human-readable turn-by-turn directions."""
    directions = []
    
    for i in range(len(path) - 1):
        frm = path[i]
        to = path[i + 1]
        ptype = path_types.get(to, "flat")
        
        frm_node = STADIUM_NODES[frm]
        to_node = STADIUM_NODES[to]
        
        # Determine direction based on coordinates
        dx = to_node["x"] - frm_node["x"]
        dy = to_node["y"] - frm_node["y"]
        
        if abs(dx) > abs(dy):
            compass = "east" if dx > 0 else "west"
        else:
            compass = "south" if dy > 0 else "north"
        
        # Build instruction
        if ptype == "elevator":
            instruction = f"Take the elevator at {frm_node['name']} to reach {to_node['name']}."
            icon = "🛗"
        elif ptype == "ramp":
            instruction = f"Follow the ramp heading {compass} towards {to_node['name']}."
            icon = "♿"
        elif ptype == "stairs":
            instruction = f"Take the stairs heading {compass} towards {to_node['name']}."
            icon = "🪜"
        else:
            instruction = f"Continue {compass} along the concourse towards {to_node['name']}."
            icon = "➡️"
        
        directions.append({
            "step": i + 1,
            "from": frm_node["name"],
            "to": to_node["name"],
            "path_type": ptype,
            "compass": compass,
            "instruction": instruction,
            "icon": icon,
            "accessible": ptype != "stairs"
        })
    
    return directions


def _list_accessibility_features(path: List[str], path_types: Dict) -> List[str]:
    """Lists accessibility features along a route."""
    features = set()
    for node_id in path:
        node = STADIUM_NODES[node_id]
        if node["type"] == "elevator":
            features.add("Elevator access available")
        if node.get("accessible"):
            features.add("Step-free path segment")
    
    for node_id in path:
        ptype = path_types.get(node_id)
        if ptype == "ramp":
            features.add("Ramp access (gentle gradient)")
        elif ptype == "elevator":
            features.add("Elevator service (wheelchair compatible)")
    
    features.add("Wide corridor suitable for wheelchair passage")
    return list(features)


def get_all_locations() -> Dict:
    """Returns all stadium locations grouped by type."""
    grouped = defaultdict(list)
    for node_id, node in STADIUM_NODES.items():
        grouped[node["type"]].append({"id": node_id, **node})
    return dict(grouped)


# ─── Real-Time Captioning Simulation ─────────────────────────────────────────

STADIUM_ANNOUNCEMENTS = [
    {"id": 1, "type": "general", "audio": "Welcome to the FIFA World Cup 2026. Please take your seats. The match will begin in 15 minutes.", "priority": "low"},
    {"id": 2, "type": "safety", "audio": "For your safety, please note the emergency exits marked with green lights on all levels.", "priority": "medium"},
    {"id": 3, "type": "crowd_control", "audio": "Attention fans in the North Stand. Please use Gate B for faster exit. Gate A is currently experiencing high traffic.", "priority": "high"},
    {"id": 4, "type": "medical", "audio": "Medical assistance is available at First Aid stations located at the North and South concourses.", "priority": "medium"},
    {"id": 5, "type": "goal", "audio": "GOAL! The stadium erupts! What a fantastic strike!", "priority": "low"},
    {"id": 6, "type": "halftime", "audio": "Half time. Food and beverage outlets are open on all concourses. Please return to your seats 5 minutes before second half kick-off.", "priority": "low"},
    {"id": 7, "type": "emergency", "audio": "ATTENTION: Due to weather conditions, please move to covered areas immediately. Follow steward instructions.", "priority": "critical"},
    {"id": 8, "type": "accessibility", "audio": "Wheelchair assistance is available at all main gates. Please approach any volunteer for help.", "priority": "medium"},
]


def get_captioning_feed(last_id: int = 0) -> Dict:
    """
    Returns captioned announcements for deaf/hard-of-hearing fans.
    Converts audio announcements to visual text directives with icons.
    """
    new_announcements = [a for a in STADIUM_ANNOUNCEMENTS if a["id"] > last_id]
    
    captioned = []
    for ann in new_announcements:
        captioned.append({
            "id": ann["id"],
            "type": ann["type"],
            "visual_text": ann["audio"],
            "icon": _get_announcement_icon(ann["type"]),
            "priority": ann["priority"],
            "visual_alert": ann["priority"] in ("high", "critical"),
            "flash_screen": ann["priority"] == "critical",
            "timestamp": datetime.utcnow().isoformat() + "Z"
        })
    
    return {
        "captions": captioned,
        "total": len(captioned),
        "last_id": max((a["id"] for a in new_announcements), default=last_id)
    }


def _get_announcement_icon(ann_type: str) -> str:
    """Maps announcement type to visual icon."""
    icons = {
        "general": "📢",
        "safety": "🛡️",
        "crowd_control": "🚧",
        "medical": "🏥",
        "goal": "⚽",
        "halftime": "⏸️",
        "emergency": "🚨",
        "accessibility": "♿",
    }
    return icons.get(ann_type, "📢")
