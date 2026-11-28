from datetime import UTC, datetime

from app.schemas import TelemetryIn
from app.sensing import SensingManager
from app.simulator import TelemetrySimulator
from app.wifi_reader import estimate_rssi_from_quality, parse_netsh_interfaces

SAMPLE_NETSH_CONNECTED = """
There is 1 interface on the system:

    Name                   : Wi-Fi
    Description            : RZ616 Wi-Fi 6E 160MHz
    State                  : connected
    SSID                   : TestHomeWiFi
    AP BSSID               : aa:bb:cc:dd:ee:ff
    Band                   : 5 GHz
    Channel                : 149
    Signal                 : 78%
    Rssi                   : -64
"""

SAMPLE_NETSH_QUALITY_ONLY = """
There is 1 interface on the system:

    Name                   : Wi-Fi
    State                  : connected
    SSID                   : TestHomeWiFi
    AP BSSID               : aa:bb:cc:dd:ee:ff
    Band                   : 2.4 GHz
    Channel                : 6
    Signal                 : 80%
"""

SAMPLE_NETSH_DISCONNECTED = """
There is 1 interface on the system:

    Name                   : Wi-Fi
    State                  : disconnected
"""


def test_parse_netsh_direct_rssi_and_redacts_identifiers() -> None:
    reading = parse_netsh_interfaces(SAMPLE_NETSH_CONNECTED)
    assert reading.connected is True
    assert reading.rssi_dbm == -64.0
    assert reading.estimated_rssi_dbm is None
    assert reading.signal_quality_percent == 78
    assert "TestHomeWiFi" not in reading.radio_link_id
    assert "aa:bb:cc" not in reading.radio_link_id
    assert reading.radio_link_id.startswith("link-5ghz-ch149-")


def test_parse_netsh_falls_back_to_estimated_rssi_explicitly() -> None:
    reading = parse_netsh_interfaces(SAMPLE_NETSH_QUALITY_ONLY)
    assert reading.connected is True
    assert reading.rssi_dbm is None
    assert reading.estimated_rssi_dbm == estimate_rssi_from_quality(80) == -60.0


def test_parse_netsh_disconnected() -> None:
    reading = parse_netsh_interfaces(SAMPLE_NETSH_DISCONNECTED)
    assert reading.connected is False
    assert reading.rssi_dbm is None


def test_repeated_identical_rssi_remains_valid_fresh_poll() -> None:
    mgr = SensingManager(initial_source="LAPTOP_LIVE", offline_timeout_sec=5.0)
    for i in range(5):
        t = TelemetryIn(
            device_id="laptop-wifi-001",
            timestamp=datetime.now(UTC),
            source="LAPTOP_LIVE",
            measurement_type="direct_rssi",
            rssi_dbm=-64.0,
            signal_quality_percent=79,
            interface="Wi-Fi",
            radio_link_id="link-5ghz-ch149-1234",
            sample_seq=i + 1,
            valid=True,
        )
        accepted, link_changed, err = mgr.ingest(t, now_monotonic=100.0 + i * 0.5)
        assert accepted is True
        assert link_changed is False
        assert err is None

    assert mgr.valid_samples == 5
    assert mgr.repeated_values == 4
    assert mgr.is_connected(now_monotonic=102.5) is True


def test_source_switch_resets_buffer_and_rejects_mismatched_source() -> None:
    mgr = SensingManager(initial_source="SIMULATION")
    sim = TelemetrySimulator(seed=42)
    sample = sim.next_sample()
    assert sample is not None
    accepted, _, _ = mgr.ingest(sample, now_monotonic=10.0)
    assert accepted is True

    mgr.switch_source("LAPTOP_LIVE")
    assert len(mgr.buffer) == 0
    assert mgr.valid_samples == 0

    accepted2, _, reason = mgr.ingest(sample, now_monotonic=11.0)
    assert accepted2 is False
    assert reason is not None and "Source mismatch" in reason


def test_simulator_scenarios_are_deterministic() -> None:
    s1 = TelemetrySimulator(seed=123)
    s2 = TelemetrySimulator(seed=123)
    vals1 = [s1.next_sample().rssi_dbm for _ in range(10)]  # type: ignore[union-attr]
    vals2 = [s2.next_sample().rssi_dbm for _ in range(10)]  # type: ignore[union-attr]
    assert vals1 == vals2

    s1.set_scenario("disconnected")
    assert s1.next_sample() is None
