import time
from datetime import UTC, datetime
from pathlib import Path

from app.config import Settings
from app.main import create_app
from fastapi.testclient import TestClient


def _make_client(tmp_path: Path) -> TestClient:
    settings = Settings(
        db_path=tmp_path / "api_test.db",
        experiment_dir=tmp_path / "raw",
        calibration_min_duration_sec=0.05,
        calibration_min_samples=5,
        calibration_max_duration_sec=5.0,
        alert_persistence_sec=0.05,
        alert_cooldown_sec=15.0,
    )
    app = create_app(settings=settings, enable_background_loop=False)
    return TestClient(app)


def test_api_end_to_end_simulation_and_websocket(tmp_path: Path) -> None:
    with _make_client(tmp_path) as client:
        r = client.get("/api/health")
        assert r.status_code == 200
        assert r.json()["status"] == "ok"

        # Switch to SIMULATION and start stable
        r = client.post("/api/simulation/start", json={"scenario": "stable"})
        assert r.status_code == 200
        assert r.json()["source"] == "SIMULATION"

        # Start calibration (requires connected device, which simulation/start already provided)
        r = client.post("/api/calibration/start", json={"quick_demo": False})
        assert r.status_code == 200
        assert r.json()["status"] == "calibrating"

        # Feed enough telemetry samples to complete calibration
        rt = client.app.state.runtime  # type: ignore[attr-defined]
        time.sleep(0.06)
        for _ in range(6):
            sample = rt.simulator.next_sample()
            assert sample is not None
            rt.process_telemetry(sample)

        st = client.get("/api/status").json()
        assert st["calibration"]["valid"] is True

        # Arm Away Mode
        r = client.post("/api/security/arm")
        assert r.status_code == 200
        assert r.json()["security_state"] == "ARMED_NORMAL"

        # Trigger sustained level shift anomaly
        rt.simulator.set_scenario("sustained_level_shift")
        for _ in range(10):
            sample = rt.simulator.next_sample()
            assert sample is not None
            rt.process_telemetry(sample)
        time.sleep(0.06)
        sample = rt.simulator.next_sample()
        assert sample is not None
        rt.process_telemetry(sample)

        st_alert = client.get("/api/status").json()
        assert st_alert["security_state"] == "ALERT"

        # Check events and acknowledge
        events = client.get("/api/events?source=SIMULATION").json()
        alert_events = [e for e in events if e["event_type"] == "security_alert"]
        assert len(alert_events) == 1
        ack_resp = client.post(f"/api/events/{alert_events[0]['id']}/ack")
        assert ack_resp.status_code == 200

        # WebSocket initial snapshot
        with client.websocket_connect("/ws/telemetry") as ws:
            msg = ws.receive_json()
            assert msg["type"] == "telemetry"
            assert msg["source"] == "SIMULATION"

        # Source mismatch returns 409
        bad_payload = {
            "device_id": "laptop-wifi-001",
            "timestamp": datetime.now(UTC).isoformat(),
            "source": "LAPTOP_LIVE",
            "measurement_type": "direct_rssi",
            "rssi_dbm": -64.0,
            "valid": True,
        }
        assert client.post("/api/telemetry", json=bad_payload).status_code == 409

        # Switching source disarms and resets calibration
        sw = client.post("/api/source", json={"source": "LAPTOP_LIVE"}).json()
        assert sw["source"] == "LAPTOP_LIVE"
        assert sw["armed"] is False
        assert sw["calibration"]["valid"] is False
