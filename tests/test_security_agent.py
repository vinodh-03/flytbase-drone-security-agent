from src.context_manager import build_event_context
from src.security_agent import analyze_context, evaluate_security_rules


def sample_frames():
    return [
        {
            "timestamp": "2026-12-02 23:56:00",
            "description": "A person walking near the main gate.",
            "telemetry": {"location": "Main Gate"},
        },
        {
            "timestamp": "2026-12-02 23:58:00",
            "description": "A person standing near the main gate.",
            "telemetry": {"location": "Main Gate"},
        },
        {
            "timestamp": "2026-12-03 00:01:00",
            "description": "A blue pickup truck near the garage.",
            "telemetry": {"location": "Garage"},
        },
        {
            "timestamp": "2026-12-03 00:02:00",
            "description": "A blue pickup truck leaving the garage.",
            "telemetry": {"location": "Garage"},
        },
    ]


def test_context_counts_objects_across_frames():
    context = build_event_context(sample_frames())
    assert context["frame_count"] == 4
    assert context["person_mentions"] == 2
    assert context["vehicle_mentions"] >= 2


def test_late_night_gate_person_triggers_high_alert():
    context = build_event_context(sample_frames())
    alerts = evaluate_security_rules(context)
    assert any(alert["severity"] == "HIGH" and "loitering" in alert["message"].lower() for alert in alerts)


def test_repeated_vehicle_activity_triggers_medium_alert():
    context = build_event_context(sample_frames())
    alerts = evaluate_security_rules(context)
    assert any(alert["severity"] == "MEDIUM" and "vehicle" in alert["message"].lower() for alert in alerts)


def test_langchain_workflow_returns_summary_and_alerts():
    result = analyze_context(build_event_context(sample_frames()))
    assert "Reviewed 4 indexed frames." in result["summary"]
    assert len(result["alerts"]) >= 2
