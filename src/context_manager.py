from collections import Counter


def build_event_context(frames: list[dict]) -> dict:
    """Aggregate object and location mentions across multiple indexed frames."""
    descriptions = [str(frame.get("description", "")) for frame in frames]
    combined = " ".join(descriptions).lower()
    locations = [str((frame.get("telemetry") or {}).get("location", "")) for frame in frames]
    return {
        "frames": frames,
        "frame_count": len(frames),
        "combined_description": combined,
        "person_mentions": combined.count("person"),
        "vehicle_mentions": sum(combined.count(word) for word in ("truck", "car", "vehicle", "pickup")),
        "location_counts": dict(Counter(location for location in locations if location)),
        "first_timestamp": frames[0].get("timestamp") if frames else None,
        "last_timestamp": frames[-1].get("timestamp") if frames else None,
    }
