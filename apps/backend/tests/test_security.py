from pathlib import Path

from app.schemas import CalibrationStatus, SignalMetrics
from app.security import SecurityEngine, make_event
from app.storage import EventStore


def _ready_cal() -> CalibrationStatus:
    return CalibrationStatus(status="ready", valid=True, source="SIMULATION")


def _metrics(activity: bool) -> SignalMetrics:
    return SignalMetrics(
        motion_score=0.85 if activity else 0.1,
        anomaly_score=0.90 if activity else 0.1,
        activity_detected=activity,
        detection_method="statistical",
    )


def test_security_state_machine_persistence_and_cooldown() -> None:
    sec = SecurityEngine(alert_persistence_sec=3.0, alert_cooldown_sec=15.0)
    cal = _ready_cal()

    # Cannot arm when offline
    ok, _ = sec.arm(connected=False, calibration=cal)
    assert ok is False

    # Arm when connected + calibrated
    ok, _ = sec.arm(connected=True, calibration=cal)
    assert ok is True
    assert sec.state == "ARMED_NORMAL"

    # Short disturbance (1.5s) -> ACTIVITY_DETECTED, no ALERT
    evs1 = sec.evaluate(True, cal, _metrics(True), 10.0, "d1", "SIMULATION", "l1")
    assert sec.state == "ACTIVITY_DETECTED"
    assert len(evs1) == 1 and evs1[0].event_type == "activity_detected"

    sec.evaluate(True, cal, _metrics(False), 11.5, "d1", "SIMULATION", "l1")
    assert sec.state == "ARMED_NORMAL"

    # Sustained anomaly >= 3.0s -> ALERT
    sec.evaluate(True, cal, _metrics(True), 20.0, "d1", "SIMULATION", "l1")
    evs_alert = sec.evaluate(True, cal, _metrics(True), 23.5, "d1", "SIMULATION", "l1")
    assert sec.state == "ALERT"
    assert len(evs_alert) == 1 and evs_alert[0].event_type == "security_alert"

    # Within cooldown (15s) -> still ALERT, no duplicate alert event
    evs_cool = sec.evaluate(True, cal, _metrics(True), 28.0, "d1", "SIMULATION", "l1")
    assert sec.state == "ALERT"
    assert len(evs_cool) == 0

    # Offline overrides safe/armed state
    evs_off = sec.evaluate(False, cal, _metrics(False), 35.0, "d1", "SIMULATION", "l1")
    assert sec.state == "OFFLINE"
    assert any(e.event_type == "device_disconnected" for e in evs_off)


def test_sqlite_event_store_persistence_and_ack(tmp_path: Path) -> None:
    db = tmp_path / "test_wiguard.db"
    store = EventStore(db)
    ev = make_event(
        "security_alert",
        "critical",
        "Indikasi aktivitas tidak wajar terdeteksi.",
        device_id="sim-wifi-001",
        data_source="SIMULATION",
        motion_score=0.8,
        anomaly_score=0.9,
        detection_method="statistical",
    )
    store.insert_event(ev)

    rows = store.list_events(source="SIMULATION")
    assert len(rows) == 1
    assert rows[0].id == ev.id
    assert rows[0].acknowledged is False

    assert store.acknowledge_event(ev.id) is True
    rows_after = store.list_events(source="SIMULATION")
    assert rows_after[0].acknowledged is True
    assert store.list_events(source="LAPTOP_LIVE") == []
