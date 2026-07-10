"""
VibePilot — Explainable AI (XAI) Crowd Reasoning Engine
Processes stadium telemetry data and generates explainable crowd management recommendations.
Uses structured prompt templates matching the FIFA blueprint specification.
"""

import csv
import io
import random
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from .zone_search import find_stadium_zone, find_diversion_targets, STADIUM_ZONES, STADIUM_GATES


# ─── XAI Prompt Templates (from Blueprint) ───────────────────────────────────

CROWD_REASONER_TEMPLATE = {
    "system_instruction": "You are a FIFA Stadium Operations Expert. Analyze the context feed and provide safety-first redirection logic.",
    "threshold": 80,
    "reasoning_pathway": "Force step-by-step logic explaining the redirection choice.",
    "output_format": "JSON",
    "fields": ["risk_level", "recommendation", "reasoning_explanation", "target_gate"]
}


def analyze_telemetry_csv(csv_content: str) -> Dict:
    """
    Processes a CSV file of stadium telemetry and runs XAI reasoning on each zone.
    
    CSV Schema: Zone_ID, Current_Occupancy, Max_Capacity, Language_Detected, Special_Assistance_Required
    
    Returns a full analysis report with per-zone XAI recommendations.
    """
    reader = csv.DictReader(io.StringIO(csv_content))
    
    zones_data = []
    for row in reader:
        # Normalize column names (strip whitespace)
        cleaned = {k.strip(): v.strip() for k, v in row.items()}
        try:
            zone = {
                "zone_id": cleaned["Zone_ID"],
                "current_occupancy": int(cleaned["Current_Occupancy"]),
                "max_capacity": int(cleaned["Max_Capacity"]),
                "language_detected": cleaned.get("Language_Detected", "Unknown"),
                "special_assistance": cleaned.get("Special_Assistance_Required", "No").lower() in ("yes", "true", "1"),
            }
            zone["occupancy_pct"] = round((zone["current_occupancy"] / zone["max_capacity"]) * 100, 1)
            zone["risk_level"] = _classify_risk(zone["occupancy_pct"])
            zones_data.append(zone)
        except (KeyError, ValueError) as e:
            continue  # Skip malformed rows
    
    # Run XAI reasoning on each zone
    analysis_results = []
    for zone in zones_data:
        result = _run_xai_reasoning(zone, zones_data)
        analysis_results.append(result)
    
    # Generate overall stadium summary
    summary = _generate_stadium_summary(zones_data, analysis_results)
    
    return {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "zones_analyzed": len(zones_data),
        "critical_zones": sum(1 for z in zones_data if z["risk_level"] == "critical"),
        "warning_zones": sum(1 for z in zones_data if z["risk_level"] == "warning"),
        "total_occupancy": sum(z["current_occupancy"] for z in zones_data),
        "total_capacity": sum(z["max_capacity"] for z in zones_data),
        "overall_occupancy_pct": round(
            sum(z["current_occupancy"] for z in zones_data) / max(sum(z["max_capacity"] for z in zones_data), 1) * 100, 1
        ),
        "summary": summary,
        "zone_analyses": analysis_results
    }


def analyze_live_zones() -> Dict:
    """Runs XAI reasoning on current live zone data (from in-memory state)."""
    zones_data = []
    for zone in STADIUM_ZONES:
        z = {
            "zone_id": zone["id"],
            "current_occupancy": zone["current_occupancy"],
            "max_capacity": zone["max_capacity"],
            "language_detected": "Mixed",
            "special_assistance": zone.get("accessibility", False),
            "occupancy_pct": round((zone["current_occupancy"] / zone["max_capacity"]) * 100, 1),
        }
        z["risk_level"] = _classify_risk(z["occupancy_pct"])
        zones_data.append(z)
    
    analysis_results = []
    for zone in zones_data:
        result = _run_xai_reasoning(zone, zones_data)
        analysis_results.append(result)
    
    summary = _generate_stadium_summary(zones_data, analysis_results)
    
    return {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "zones_analyzed": len(zones_data),
        "critical_zones": sum(1 for z in zones_data if z["risk_level"] == "critical"),
        "warning_zones": sum(1 for z in zones_data if z["risk_level"] == "warning"),
        "total_occupancy": sum(z["current_occupancy"] for z in zones_data),
        "total_capacity": sum(z["max_capacity"] for z in zones_data),
        "overall_occupancy_pct": round(
            sum(z["current_occupancy"] for z in zones_data) / max(sum(z["max_capacity"] for z in zones_data), 1) * 100, 1
        ),
        "summary": summary,
        "zone_analyses": analysis_results
    }


def _run_xai_reasoning(zone: Dict, all_zones: List[Dict]) -> Dict:
    """
    Core XAI reasoning cycle for a single zone.
    Generates explainable recommendation with full reasoning trace.
    """
    result = {
        "zone_id": zone["zone_id"],
        "occupancy_pct": zone["occupancy_pct"],
        "risk_level": zone["risk_level"],
        "language_detected": zone["language_detected"],
        "special_assistance": zone["special_assistance"],
        "recommendation": None,
        "reasoning_explanation": None,
        "target_gate": None,
        "action_priority": None,
        "reasoning_steps": [],
        "megaphone_script": None
    }
    
    # Step 1: Threshold check
    if zone["occupancy_pct"] < CROWD_REASONER_TEMPLATE["threshold"]:
        result["recommendation"] = "No action required. Zone is within safe operating capacity."
        result["reasoning_explanation"] = (
            f"Zone {zone['zone_id']} is at {zone['occupancy_pct']}% capacity, "
            f"which is below the {CROWD_REASONER_TEMPLATE['threshold']}% safety threshold. "
            f"Current flow rates are sustainable. Continue normal monitoring."
        )
        result["action_priority"] = "low"
        result["reasoning_steps"] = [
            f"Step 1: Checked occupancy — {zone['occupancy_pct']}% is below {CROWD_REASONER_TEMPLATE['threshold']}% threshold.",
            "Step 2: No capacity risk detected.",
            "Step 3: Recommendation — maintain standard operations."
        ]
        return result
    
    # Step 2: Find diversion targets
    diversion_zones = []
    for z in all_zones:
        if z["zone_id"] != zone["zone_id"] and z["occupancy_pct"] < 60:
            diversion_zones.append(z)
    diversion_zones.sort(key=lambda d: d["occupancy_pct"])
    
    # Step 3: Compute time-to-critical
    excess_rate = max(zone["occupancy_pct"] - 80, 1)
    minutes_to_critical = max(1, round((100 - zone["occupancy_pct"]) / (excess_rate * 0.5)))
    
    # Step 4: Find associated gates
    zone_data = find_stadium_zone(STADIUM_ZONES, zone["zone_id"])
    source_gates = zone_data["entry_gates"] if zone_data else ["Unknown"]
    
    # Step 5: Determine target gate
    target_gate = None
    target_zone = None
    if diversion_zones:
        target_zone = diversion_zones[0]
        # Find a gate for the target zone
        target_zone_data = find_stadium_zone(STADIUM_ZONES, target_zone["zone_id"])
        if target_zone_data and target_zone_data.get("entry_gates"):
            target_gate = target_zone_data["entry_gates"][0]
    
    # Step 6: Build reasoning chain
    is_critical = zone["risk_level"] == "critical"
    
    reasoning_steps = [
        f"Step 1: Zone {zone['zone_id']} occupancy detected at {zone['occupancy_pct']}% — "
        f"{'EXCEEDS' if zone['occupancy_pct'] >= 90 else 'ABOVE'} the {CROWD_REASONER_TEMPLATE['threshold']}% safety threshold.",
        
        f"Step 2: Current entry rate via {', '.join(source_gates)} exceeds sustainable exit rate. "
        f"At current flow, zone will reach critical density in approximately {minutes_to_critical} minutes.",
        
        f"Step 3: {'CRITICAL SAFETY RISK — Immediate crowd diversion required.' if is_critical else 'WARNING — Proactive crowd management recommended to prevent escalation.'}",
    ]
    
    if target_zone and target_gate:
        reasoning_steps.append(
            f"Step 4: Identified {target_zone['zone_id']} ({target_zone['occupancy_pct']}% capacity) as optimal diversion target via {target_gate}. "
            f"This zone has {100 - target_zone['occupancy_pct']:.0f}% available capacity."
        )
    else:
        reasoning_steps.append(
            "Step 4: No suitable diversion target found under 60% capacity. Recommend restricting entry at source gates and escalating to Ops Control."
        )
    
    if zone["special_assistance"]:
        reasoning_steps.append(
            f"Step 5: ACCESSIBILITY ALERT — Special assistance required in {zone['zone_id']}. Ensure diversion route is step-free and wheelchair accessible."
        )
    
    if zone["language_detected"] not in ("English", "Unknown", "Mixed"):
        reasoning_steps.append(
            f"Step 6: LANGUAGE CONTEXT — Primary language detected: {zone['language_detected']}. "
            f"Megaphone announcements should be in {zone['language_detected']} first, then English."
        )
    
    # Build final recommendation
    if is_critical:
        recommendation = (
            f"CRITICAL: Immediately restrict entry at {', '.join(source_gates)} and initiate crowd diversion "
            f"{'to ' + target_gate + ' (serving ' + target_zone['zone_id'] + ')' if target_gate else 'to nearest available gate'}. "
            f"Deploy additional stewards to {zone['zone_id']}. Notify Ops Control Room."
        )
    else:
        recommendation = (
            f"WARNING: Begin proactive crowd management at {', '.join(source_gates)}. "
            f"{'Redirect incoming flow to ' + target_gate + ' (serving ' + target_zone['zone_id'] + ', currently at ' + str(target_zone['occupancy_pct']) + '% capacity)' if target_gate else 'Reduce entry rate and prepare diversion plan'}. "
            f"Monitor for escalation within {minutes_to_critical} minutes."
        )
    
    reasoning_explanation = (
        f"Zone {zone['zone_id']} is at {zone['occupancy_pct']}% capacity, "
        f"{'which is critically above' if is_critical else 'which exceeds'} the safe operating threshold of {CROWD_REASONER_TEMPLATE['threshold']}%. "
        f"Entry swipes via {', '.join(source_gates)} are exceeding the exit rate, creating a projected bottleneck in {minutes_to_critical} minutes. "
    )
    if target_zone and target_gate:
        reasoning_explanation += (
            f"Initiating diversion to {target_gate} ({target_zone['zone_id']}) which is at only {target_zone['occupancy_pct']}% capacity, "
            f"providing {target_zone.get('max_capacity', 10000) - target_zone.get('current_occupancy', 0):,} available slots. "
        )
    reasoning_explanation += (
        f"This recommendation prioritizes fan safety while maintaining event flow."
    )
    
    # Generate megaphone script
    megaphone = _generate_megaphone_script(zone, target_gate, target_zone, source_gates)
    
    result["recommendation"] = recommendation
    result["reasoning_explanation"] = reasoning_explanation
    result["target_gate"] = target_gate
    result["action_priority"] = "critical" if is_critical else "high"
    result["reasoning_steps"] = reasoning_steps
    result["minutes_to_critical"] = minutes_to_critical
    result["megaphone_script"] = megaphone
    result["diversion_options"] = [
        {"zone_id": d["zone_id"], "occupancy_pct": d["occupancy_pct"]}
        for d in diversion_zones[:3]
    ]
    
    return result


def _generate_megaphone_script(zone: Dict, target_gate: str, target_zone: Dict, source_gates: List[str]) -> Dict:
    """Generates multilingual megaphone announcement scripts."""
    lang = zone.get("language_detected", "English")
    
    scripts = {}
    
    # English version
    if target_gate:
        scripts["en"] = (
            f"Attention please. For your comfort and safety, we are directing fans to {target_gate}. "
            f"Please follow the stewards' guidance. Thank you for your cooperation."
        )
    else:
        scripts["en"] = (
            f"Attention please. This area is reaching capacity. "
            f"Please follow steward instructions for alternative entry points. Thank you."
        )
    
    # Spanish version
    scripts["es"] = (
        f"Atención por favor. Para su comodidad y seguridad, estamos dirigiendo a los aficionados hacia {target_gate or 'la entrada alternativa'}. "
        f"Por favor, sigan las indicaciones de los voluntarios. Gracias por su cooperación."
    )
    
    # Arabic version (Modern Standard)
    scripts["ar"] = (
        f"انتباه من فضلكم. من أجل راحتكم وسلامتكم، نوجه المشجعين إلى {target_gate or 'المدخل البديل'}. "
        f"يرجى اتباع إرشادات المتطوعين. شكراً لتعاونكم."
    )
    
    # Moroccan Arabic (Darija) version
    scripts["ar_MA"] = (
        f"عافاكم الانتباه. باش تكونو فالأمان، كنوجهو الجمهور ل {target_gate or 'الباب الآخر'}. "
        f"تبعو المتطوعين عافاكم. شكراً ليكم."
    )
    
    # Portuguese version
    scripts["pt"] = (
        f"Atenção, por favor. Para seu conforto e segurança, estamos direcionando os torcedores para {target_gate or 'a entrada alternativa'}. "
        f"Por favor, sigam as orientações dos voluntários. Obrigado pela cooperação."
    )
    
    # French version
    fr_fallback = "une autre porte"
    scripts["fr"] = (
        f"Attention. Pour votre confort et votre securite, nous dirigeons les supporters vers {target_gate or fr_fallback}. "
        f"Veuillez suivre les instructions des benevoles. Merci de votre cooperation."
    )
    
    return {
        "primary_language": lang,
        "scripts": scripts,
        "urgency": "critical" if zone.get("risk_level") == "critical" else "standard"
    }


def _classify_risk(occupancy_pct: float) -> str:
    """Classifies risk level based on occupancy percentage."""
    if occupancy_pct >= 90:
        return "critical"
    elif occupancy_pct >= 80:
        return "warning"
    elif occupancy_pct >= 60:
        return "elevated"
    else:
        return "normal"


def _generate_stadium_summary(zones: List[Dict], analyses: List[Dict]) -> str:
    """Generates an overall stadium situation summary."""
    critical = [z for z in zones if z["risk_level"] == "critical"]
    warning = [z for z in zones if z["risk_level"] == "warning"]
    total_occ = sum(z["current_occupancy"] for z in zones)
    total_cap = sum(z["max_capacity"] for z in zones)
    overall_pct = round(total_occ / max(total_cap, 1) * 100, 1)
    
    summary_parts = [
        f"Stadium-wide occupancy is at {overall_pct}% ({total_occ:,}/{total_cap:,})."
    ]
    
    if critical:
        crit_ids = ", ".join(z["zone_id"] for z in critical)
        summary_parts.append(
            f"⚠️ CRITICAL: {len(critical)} zone(s) ({crit_ids}) are at or above 90% capacity and require immediate crowd diversion."
        )
    
    if warning:
        warn_ids = ", ".join(z["zone_id"] for z in warning)
        summary_parts.append(
            f"🟡 WARNING: {len(warning)} zone(s) ({warn_ids}) are above 80% capacity. Proactive management recommended."
        )
    
    normal = len(zones) - len(critical) - len(warning)
    if normal > 0:
        summary_parts.append(
            f"✅ {normal} zone(s) are operating within normal parameters."
        )
    
    actions = [a for a in analyses if a.get("action_priority") in ("critical", "high")]
    if actions:
        summary_parts.append(
            f"📋 {len(actions)} action item(s) generated. Review zone-level recommendations below."
        )
    
    return " ".join(summary_parts)
