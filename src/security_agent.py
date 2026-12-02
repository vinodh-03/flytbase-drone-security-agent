from datetime import datetime


def evaluate_security_rules(context: dict) -> list[dict]:
    """Apply transparent prototype rules to the aggregated frame context."""
    alerts = []
    frames = context.get("frames", [])

    gate_person_frames = []
    for frame in frames:
        description = str(frame.get("description", "")).lower()
        telemetry = frame.get("telemetry") or {}
        location = str(telemetry.get("location", "")).lower()
        timestamp = str(frame.get("timestamp", ""))
        hour = _extract_hour(timestamp)
        if "person" in description and "gate" in (description + " " + location) and hour is not None and (hour >= 22 or hour < 5):
            gate_person_frames.append(frame)

    if len(gate_person_frames) >= 2:
        last = gate_person_frames[-1]
        alerts.append({
            "severity": "HIGH",
            "timestamp": last.get("timestamp", ""),
            "message": f"Possible loitering: a person was observed near the main gate in {len(gate_person_frames)} late-night frames.",
        })

    if context.get("vehicle_mentions", 0) >= 2:
        alerts.append({
            "severity": "MEDIUM",
            "timestamp": context.get("last_timestamp") or "",
            "message": "Repeated vehicle activity detected across the indexed frames. Review the vehicle events.",
        })

    return alerts


def _extract_hour(timestamp: str):
    try:
        # Supports both full date/time strings and HH:MM-style timestamps.
        return datetime.fromisoformat(timestamp).hour if "-" in timestamp else int(timestamp.split(":")[0])
    except (ValueError, IndexError):
        return None


def analyze_context(context: dict) -> dict:
    """Run the context analysis through a LangChain Runnable when available.

    The rule logic remains deterministic and testable. LangChain is used as the
    orchestration layer; this prototype does not claim to use an external chat LLM.
    """
    def _analysis(payload):
        alerts = evaluate_security_rules(payload)
        summary = (
            f"Reviewed {payload.get('frame_count', 0)} indexed frames. "
            f"Person mentions: {payload.get('person_mentions', 0)}; "
            f"vehicle mentions: {payload.get('vehicle_mentions', 0)}."
        )
        return {"summary": summary, "alerts": alerts}

    try:
        from langchain_core.runnables import RunnableLambda
        workflow = RunnableLambda(_analysis)
        return workflow.invoke(context)
    except ImportError:
        # Allows the rule engine to remain usable in minimal test environments.
        return _analysis(context)
