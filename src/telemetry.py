from datetime import datetime, timedelta


def sample_telemetry(timestamp: str, index: int = 0) -> dict:
    """Return deterministic simulated telemetry for a sampled video frame."""
    return {
        "timestamp": timestamp,
        "latitude": 17.72 + (index * 0.0001),
        "longitude": 83.30 + (index * 0.0001),
        "altitude_m": 18.0 + (index % 4) * 0.5,
        "location": "Main Gate" if index % 2 == 0 else "Driveway",
    }


def generate_telemetry(count: int = 5, start_time: datetime | None = None) -> list[dict]:
    """Generate a small time-ordered telemetry sequence for tests and demos."""
    start = start_time or datetime(2026, 12, 2, 23, 55)
    return [
        {
            "timestamp": (start + timedelta(minutes=i)).strftime("%Y-%m-%d %H:%M:%S"),
            "latitude": 17.72 + i * 0.0001,
            "longitude": 83.30 + i * 0.0001,
            "altitude_m": 18.0 + (i % 3) * 0.5,
            "location": "Main Gate" if i < 3 else "Driveway",
        }
        for i in range(count)
    ]
