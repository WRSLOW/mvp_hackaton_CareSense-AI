import time
from collections import deque
from dataclasses import dataclass

from app.schemas import DataSource, DeviceStatus, MeasurementType, TelemetryIn


@dataclass(frozen=True)
class BufferedSample:
    """Internal timestamped sample preserving raw RSSI and freshness metadata."""

    monotonic_ts: float
    wall_ts: str
    rssi_dbm: float
    measurement_type: MeasurementType
    signal_quality_percent: int | None
    sample_seq: int


class SensingManager:
    """Manages active data source, source isolation, and time-bounded rolling buffer."""

    def __init__(
        self,
        initial_source: DataSource = "LAPTOP_LIVE",
        history_duration_sec: float = 120.0,
        offline_timeout_sec: float = 5.0,
    ) -> None:
        self.active_source: DataSource = initial_source
        self.history_duration_sec = history_duration_sec
        self.offline_timeout_sec = offline_timeout_sec
        self.buffer: deque[BufferedSample] = deque()

        self.device_id: str | None = None
        self.interface: str | None = None
        self.radio_link_id: str | None = None
        self.last_valid_monotonic: float | None = None
        self.last_seen_iso: str | None = None
        self.last_rssi: float | None = None
        self.valid_samples: int = 0
        self.failed_polls: int = 0
        self.repeated_values: int = 0
        self.last_error: str | None = None
        self.acquisition_method: str = self._method_for_source(initial_source)

    @staticmethod
    def _method_for_source(source: DataSource) -> str:
        if source == "LAPTOP_LIVE":
            return "windows_netsh_wlan"
        if source == "SIMULATION":
            return "deterministic_simulator"
        return "arduino_uno_q_http"

    def switch_source(self, new_source: DataSource) -> bool:
        """Switch active source and clear buffers/metrics to prevent cross-contamination."""
        if new_source == self.active_source:
            return False
        self.active_source = new_source
        self.acquisition_method = self._method_for_source(new_source)
        self.reset_stream()
        return True

    def reset_stream(self) -> None:
        self.buffer.clear()
        self.device_id = None
        self.interface = None
        self.radio_link_id = None
        self.last_valid_monotonic = None
        self.last_seen_iso = None
        self.last_rssi = None
        self.valid_samples = 0
        self.failed_polls = 0
        self.repeated_values = 0
        self.last_error = None

    def ingest(
        self,
        telemetry: TelemetryIn,
        now_monotonic: float | None = None,
    ) -> tuple[bool, bool, str | None]:
        """Ingest telemetry for the active source.

        Returns (accepted, link_changed, reject_reason).
        """
        if telemetry.source != self.active_source:
            return False, False, f"Source mismatch: expected {self.active_source}, got {telemetry.source}"

        mono = now_monotonic if now_monotonic is not None else time.monotonic()
        self.device_id = telemetry.device_id
        self.interface = telemetry.interface

        link_changed = (
            self.radio_link_id is not None
            and telemetry.valid
            and telemetry.radio_link_id != self.radio_link_id
        )

        if not telemetry.valid:
            self.failed_polls += 1
            self.last_error = telemetry.error_reason or "Invalid telemetry reading"
            return False, False, self.last_error

        rssi = telemetry.effective_rssi()
        if rssi is None:
            self.failed_polls += 1
            self.last_error = "Missing RSSI value"
            return False, False, self.last_error

        if link_changed:
            self.buffer.clear()

        if self.last_rssi is not None and rssi == self.last_rssi:
            self.repeated_values += 1

        self.last_rssi = rssi
        self.radio_link_id = telemetry.radio_link_id
        self.last_valid_monotonic = mono
        self.last_seen_iso = telemetry.timestamp.isoformat()
        self.valid_samples += 1
        self.last_error = None

        self.buffer.append(
            BufferedSample(
                monotonic_ts=mono,
                wall_ts=telemetry.timestamp.isoformat(),
                rssi_dbm=rssi,
                measurement_type=telemetry.measurement_type,
                signal_quality_percent=telemetry.signal_quality_percent,
                sample_seq=telemetry.sample_seq,
            )
        )
        self._prune_buffer(mono)
        return True, link_changed, None

    def _prune_buffer(self, now_monotonic: float) -> None:
        cutoff = now_monotonic - self.history_duration_sec
        while self.buffer and self.buffer[0].monotonic_ts < cutoff:
            self.buffer.popleft()

    def is_connected(self, now_monotonic: float | None = None) -> bool:
        if self.last_valid_monotonic is None:
            return False
        mono = now_monotonic if now_monotonic is not None else time.monotonic()
        return (mono - self.last_valid_monotonic) <= self.offline_timeout_sec

    def effective_hz(self, now_monotonic: float | None = None, window_sec: float = 10.0) -> float:
        if len(self.buffer) < 2:
            return 0.0
        mono = now_monotonic if now_monotonic is not None else time.monotonic()
        cutoff = mono - window_sec
        recent = [s for s in self.buffer if s.monotonic_ts >= cutoff]
        if len(recent) < 2:
            return 0.0
        span = recent[-1].monotonic_ts - recent[0].monotonic_ts
        if span <= 0.0:
            return 0.0
        return round((len(recent) - 1) / span, 2)

    def window_samples(
        self,
        window_sec: float,
        now_monotonic: float | None = None,
    ) -> list[BufferedSample]:
        mono = now_monotonic if now_monotonic is not None else time.monotonic()
        cutoff = mono - window_sec
        return [s for s in self.buffer if s.monotonic_ts >= cutoff]

    def device_status(self, now_monotonic: float | None = None) -> DeviceStatus:
        return DeviceStatus(
            device_id=self.device_id,
            source=self.active_source,
            connected=self.is_connected(now_monotonic),
            interface=self.interface,
            radio_link_id=self.radio_link_id,
            acquisition_method=self.acquisition_method,
            last_seen=self.last_seen_iso,
            effective_hz=self.effective_hz(now_monotonic),
            valid_samples=self.valid_samples,
            failed_polls=self.failed_polls,
            repeated_values=self.repeated_values,
            last_error=self.last_error,
        )
