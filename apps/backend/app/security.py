import uuid
from datetime import UTC, datetime

from app.schemas import (
    CalibrationStatus,
    DataSource,
    EventRecord,
    SecurityState,
    SignalMetrics,
)

LED_PATTERNS: dict[SecurityState, str] = {
    "OFFLINE": "offline",
    "CALIBRATING": "calibrating",
    "READY": "ready",
    "DISARMED": "idle",
    "ARMED_NORMAL": "shield",
    "ACTIVITY_DETECTED": "activity",
    "ALERT": "alert",
}

ALERT_MESSAGE_TEXT = (
    "Indikasi aktivitas tidak wajar terdeteksi. "
    "Silakan lakukan verifikasi melalui CCTV."
)


def make_event(
    event_type: str,
    severity: str,
    description: str,
    device_id: str,
    data_source: DataSource,
    radio_link_id: str | None = None,
    motion_score: float | None = None,
    anomaly_score: float | None = None,
    detection_method: str = "system",
) -> EventRecord:
    sev: str = severity if severity in ("info", "warning", "critical") else "info"
    return EventRecord(
        id=str(uuid.uuid4())[:12],
        timestamp=datetime.now(UTC).isoformat(),
        event_type=event_type,
        severity=sev,  # type: ignore[arg-type]
        description=description,
        device_id=device_id,
        data_source=data_source,
        radio_link_id=radio_link_id,
        motion_score=motion_score,
        anomaly_score=anomaly_score,
        detection_method=detection_method,
        acknowledged=False,
    )


class SecurityEngine:
    """Security state machine with temporal persistence, hysteresis, and cooldown."""

    def __init__(
        self,
        alert_persistence_sec: float = 3.0,
        alert_cooldown_sec: float = 15.0,
    ) -> None:
        self.alert_persistence_sec = alert_persistence_sec
        self.alert_cooldown_sec = alert_cooldown_sec
        self.state: SecurityState = "OFFLINE"
        self.armed: bool = False
        self.alert_message: str | None = None

        self._activity_since_mono: float | None = None
        self._last_alert_mono: float | None = None

    @property
    def led_pattern(self) -> str:
        return LED_PATTERNS[self.state]

    def reset_for_source_switch(self) -> None:
        self.armed = False
        self.state = "OFFLINE"
        self.alert_message = None
        self._activity_since_mono = None
        self._last_alert_mono = None

    def arm(self, connected: bool, calibration: CalibrationStatus) -> tuple[bool, str | None]:
        if not connected:
            return False, "Cannot activate Away Mode while device is OFFLINE"
        if not calibration.valid or calibration.status != "ready":
            return False, "Cannot activate Away Mode before calibration completes"
        self.armed = True
        self.state = "ARMED_NORMAL"
        self.alert_message = None
        self._activity_since_mono = None
        return True, None

    def disarm(self, connected: bool, calibration: CalibrationStatus) -> None:
        self.armed = False
        self.alert_message = None
        self._activity_since_mono = None
        if not connected:
            self.state = "OFFLINE"
        elif calibration.status == "calibrating":
            self.state = "CALIBRATING"
        else:
            self.state = "DISARMED"

    def evaluate(
        self,
        connected: bool,
        calibration: CalibrationStatus,
        metrics: SignalMetrics,
        now_monotonic: float,
        device_id: str,
        source: DataSource,
        radio_link_id: str | None,
    ) -> list[EventRecord]:
        """Update state machine and return any new security events to persist."""
        events: list[EventRecord] = []
        prev_state = self.state

        if not connected:
            self.state = "OFFLINE"
            self._activity_since_mono = None
            if prev_state != "OFFLINE" and prev_state != "DISARMED":
                events.append(
                    make_event(
                        "device_disconnected",
                        "warning",
                        f"Sensor {source} offline atau timeout (>5s)",
                        device_id=device_id,
                        data_source=source,
                        radio_link_id=radio_link_id,
                    )
                )
            return events

        if calibration.status == "calibrating":
            self.state = "CALIBRATING"
            self._activity_since_mono = None
            return events

        if not self.armed:
            self.state = "READY" if calibration.valid else "DISARMED"
            self.alert_message = None
            self._activity_since_mono = None
            return events

        # Armed monitoring
        if metrics.activity_detected:
            if self._activity_since_mono is None:
                self._activity_since_mono = now_monotonic
            elapsed = now_monotonic - self._activity_since_mono

            if elapsed >= self.alert_persistence_sec:
                self.state = "ALERT"
                self.alert_message = ALERT_MESSAGE_TEXT
                cooldown_ok = (
                    self._last_alert_mono is None
                    or (now_monotonic - self._last_alert_mono) >= self.alert_cooldown_sec
                )
                if cooldown_ok:
                    self._last_alert_mono = now_monotonic
                    events.append(
                        make_event(
                            "security_alert",
                            "critical",
                            ALERT_MESSAGE_TEXT,
                            device_id=device_id,
                            data_source=source,
                            radio_link_id=radio_link_id,
                            motion_score=metrics.motion_score,
                            anomaly_score=metrics.anomaly_score,
                            detection_method=metrics.detection_method,
                        )
                    )
            else:
                self.state = "ACTIVITY_DETECTED"
                if prev_state == "ARMED_NORMAL":
                    events.append(
                        make_event(
                            "activity_detected",
                            "warning",
                            "Perubahan karakteristik sinyal WiFi terdeteksi",
                            device_id=device_id,
                            data_source=source,
                            radio_link_id=radio_link_id,
                            motion_score=metrics.motion_score,
                            anomaly_score=metrics.anomaly_score,
                            detection_method=metrics.detection_method,
                        )
                    )
        else:
            self._activity_since_mono = None
            self.state = "ARMED_NORMAL"
            self.alert_message = None

        return events
