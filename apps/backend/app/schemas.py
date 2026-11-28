from datetime import UTC, datetime
from typing import Literal

from pydantic import BaseModel, Field, model_validator

DataSource = Literal["SIMULATION", "LAPTOP_LIVE", "ARDUINO_LIVE"]
MeasurementType = Literal["direct_rssi", "estimated_rssi", "simulated"]
SecurityState = Literal[
    "OFFLINE",
    "CALIBRATING",
    "READY",
    "DISARMED",
    "ARMED_NORMAL",
    "ACTIVITY_DETECTED",
    "ALERT",
]
DetectionMethod = Literal["statistical", "isolation_forest", "hybrid", "unavailable"]
SimulationScenario = Literal[
    "stable",
    "noise",
    "short_disturbance",
    "sustained_level_shift",
    "sustained_variance",
    "disconnected",
    "reconnected",
]
ExperimentLabel = Literal[
    "unlabeled",
    "still_baseline",
    "human_movement",
    "visual_obstruction",
]


class TelemetryIn(BaseModel):
    """Unified telemetry contract across SIMULATION, LAPTOP_LIVE, and ARDUINO_LIVE."""

    device_id: str = Field(min_length=1, max_length=64)
    timestamp: datetime
    source: DataSource
    measurement_type: MeasurementType
    rssi_dbm: float | None = Field(default=None, ge=-120.0, le=0.0)
    estimated_rssi_dbm: float | None = Field(default=None, ge=-120.0, le=0.0)
    signal_quality_percent: int | None = Field(default=None, ge=0, le=100)
    interface: str = Field(default="unknown", min_length=1, max_length=64)
    radio_link_id: str = Field(default="unknown-link", min_length=1, max_length=64)
    sample_seq: int = Field(default=0, ge=0)
    valid: bool = True
    error_reason: str | None = Field(default=None, max_length=160)

    @model_validator(mode="after")
    def check_measurement_consistency(self) -> "TelemetryIn":
        if not self.valid:
            return self
        if self.measurement_type in ("direct_rssi", "simulated") and self.rssi_dbm is None:
            raise ValueError("rssi_dbm is required when valid=True and measurement_type is direct_rssi or simulated")
        if self.measurement_type == "estimated_rssi" and self.estimated_rssi_dbm is None:
            raise ValueError("estimated_rssi_dbm is required when valid=True and measurement_type is estimated_rssi")
        return self

    def effective_rssi(self) -> float | None:
        if not self.valid:
            return None
        if self.rssi_dbm is not None:
            return self.rssi_dbm
        return self.estimated_rssi_dbm


class TelemetryResponse(BaseModel):
    accepted: bool
    security_state: SecurityState
    led_pattern: str
    calibration_valid: bool


class SourceSwitchRequest(BaseModel):
    source: DataSource


class CalibrationStartRequest(BaseModel):
    quick_demo: bool = False


class SimulationStartRequest(BaseModel):
    scenario: SimulationScenario = "stable"


class ExperimentStartRequest(BaseModel):
    session_name: str | None = Field(default=None, max_length=64)


class ExperimentLabelRequest(BaseModel):
    label: ExperimentLabel


class SignalPoint(BaseModel):
    timestamp: str
    raw_rssi: float
    smoothed_rssi: float
    baseline_median: float | None = None
    activity_detected: bool = False
    alert_active: bool = False


class SignalMetrics(BaseModel):
    current_rssi: float | None = None
    smoothed_rssi: float | None = None
    measurement_type: MeasurementType | None = None
    signal_quality_percent: int | None = None
    mean_rssi: float | None = None
    median_rssi: float | None = None
    std_rssi: float | None = None
    variance_rssi: float | None = None
    signal_range: float | None = None
    trimmed_range: float | None = None
    mean_abs_diff: float | None = None
    mad: float | None = None
    baseline_deviation: float | None = None
    motion_score: float = 0.0
    anomaly_score: float = 0.0
    activity_detected: bool = False
    detection_method: DetectionMethod = "unavailable"
    model_ready: bool = False
    sample_count: int = 0
    effective_hz: float = 0.0


class CalibrationStatus(BaseModel):
    status: Literal["idle", "calibrating", "ready", "failed"] = "idle"
    valid: bool = False
    quick_demo: bool = False
    source: DataSource | None = None
    radio_link_id: str | None = None
    progress_percent: float = 0.0
    elapsed_sec: float = 0.0
    min_duration_sec: float = 60.0
    max_duration_sec: float = 120.0
    valid_samples: int = 0
    min_samples: int = 100
    baseline_mean: float | None = None
    baseline_median: float | None = None
    baseline_std: float | None = None
    baseline_mad: float | None = None
    baseline_range: float | None = None
    flat_baseline: bool = False
    message: str = "Calibration required"
    completed_at: str | None = None


class DeviceStatus(BaseModel):
    device_id: str | None = None
    source: DataSource
    connected: bool = False
    interface: str | None = None
    radio_link_id: str | None = None
    acquisition_method: str = "none"
    last_seen: str | None = None
    effective_hz: float = 0.0
    valid_samples: int = 0
    failed_polls: int = 0
    repeated_values: int = 0
    last_error: str | None = None


class EventRecord(BaseModel):
    id: str
    timestamp: str
    event_type: str
    severity: Literal["info", "warning", "critical"]
    description: str
    device_id: str
    data_source: DataSource
    radio_link_id: str | None = None
    motion_score: float | None = None
    anomaly_score: float | None = None
    detection_method: str
    acknowledged: bool = False


class ExperimentStatus(BaseModel):
    active: bool = False
    session_id: str | None = None
    current_label: ExperimentLabel = "unlabeled"
    recorded_rows: int = 0


class SystemStatusSnapshot(BaseModel):
    type: Literal["telemetry"] = "telemetry"
    timestamp: str = Field(default_factory=lambda: datetime.now(UTC).isoformat())
    source: DataSource
    simulation_scenario: SimulationScenario | None = None
    security_state: SecurityState
    armed: bool = False
    led_pattern: str = "offline"
    alert_message: str | None = None
    device: DeviceStatus
    calibration: CalibrationStatus
    signal: SignalMetrics
    experiment: ExperimentStatus
    history: list[SignalPoint] = Field(default_factory=list)
