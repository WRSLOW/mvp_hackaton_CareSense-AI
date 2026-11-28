import math
import random
from datetime import UTC, datetime

from app.schemas import SimulationScenario, TelemetryIn


class TelemetrySimulator:
    """Deterministic synthetic RSSI generator for automated tests and demo fallback."""

    def __init__(self, seed: int = 42, device_id: str = "sim-wifi-001") -> None:
        self._seed = seed
        self._rng = random.Random(seed)
        self.device_id = device_id
        self.scenario: SimulationScenario = "stable"
        self._seq = 0
        self._step = 0

    def set_scenario(self, scenario: SimulationScenario) -> None:
        self.scenario = scenario
        self._step = 0

    def reset(self) -> None:
        self._rng = random.Random(self._seed)
        self._seq = 0
        self._step = 0

    def next_sample(self) -> TelemetryIn | None:
        """Generate next deterministic telemetry sample, or None when disconnected."""
        self._seq += 1
        self._step += 1
        now = datetime.now(UTC)

        if self.scenario == "disconnected":
            return None

        base = -58.0
        if self.scenario in ("stable", "reconnected"):
            rssi = base + self._rng.gauss(0.0, 0.25)
        elif self.scenario == "noise":
            rssi = base + self._rng.gauss(0.0, 0.9)
        elif self.scenario == "short_disturbance":
            # Brief 1.5s spike (6 samples at 4 Hz) then back to baseline
            if 4 <= self._step <= 9:
                rssi = base - 7.5 + self._rng.gauss(0.0, 1.5)
            else:
                rssi = base + self._rng.gauss(0.0, 0.3)
        elif self.scenario == "sustained_level_shift":
            rssi = (base - 9.0) + self._rng.gauss(0.0, 0.6)
        elif self.scenario == "sustained_variance":
            wave = 6.5 * math.sin(self._step * 0.8)
            rssi = base + wave + self._rng.gauss(0.0, 2.2)
        else:
            rssi = base

        rssi = round(max(-115.0, min(-15.0, rssi)), 2)
        quality = max(0, min(100, int((rssi + 100.0) * 2.0)))

        return TelemetryIn(
            device_id=self.device_id,
            timestamp=now,
            source="SIMULATION",
            measurement_type="simulated",
            rssi_dbm=rssi,
            estimated_rssi_dbm=None,
            signal_quality_percent=quality,
            interface="sim0",
            radio_link_id="sim-link-001",
            sample_seq=self._seq,
            valid=True,
        )
