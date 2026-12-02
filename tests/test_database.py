from src.database import DroneDatabase


def test_frame_is_saved_and_searchable(tmp_path):
    database = DroneDatabase(tmp_path / "test.db")
    database.initialize()
    database.add_frame(
        timestamp="2026-12-02 23:58:00",
        frame_number=12,
        description="A blue pickup truck near the garage.",
        telemetry={"location": "Garage", "altitude_m": 18.5},
    )

    recent = database.get_recent_frames()
    assert len(recent) == 1
    assert recent[0]["frame_number"] == 12
    assert recent[0]["telemetry"]["location"] == "Garage"

    matches = database.search_frames("pickup")
    assert len(matches) == 1
    assert "blue pickup truck" in matches[0]["description"]


def test_identical_alerts_are_not_duplicated(tmp_path):
    database = DroneDatabase(tmp_path / "test.db")
    database.initialize()
    alert = ("HIGH", "Possible loitering near main gate.", "2026-12-02 23:58:00")

    database.add_alert(*alert)
    database.add_alert(*alert)

    alerts = database.get_alerts()
    assert len(alerts) == 1
    assert alerts[0]["severity"] == "HIGH"
