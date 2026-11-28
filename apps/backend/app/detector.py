import math
from datetime import UTC, datetime

import numpy as np
from sklearn.ensemble import IsolationForest  # type: ignore[import-untyped]

from app.schemas import CalibrationStatus, DataSource, DetectionMethod, SignalMetrics
from app.sensing import BufferedSample

_FEATURE_KEYS = (
    "mean_rssi",
    "median_rssi",
    "std_rssi",
    "variance_rssi",
    "signal_range",
    "trimmed_range",
    "mean_abs_diff",
    "mad",
    "baseline_deviation",
)


def _safe_float(value: float, default: float = 0.0) -> float:
    if math.isnan(value) or math.isinf(value):
        return default
    return round(float(value), 4)


def apply_median_filter(values: list[float], filter_size: int) -> float:
    """Return median of trailing `filter_size` samples; falls back to latest value if <= 1."""
    if not values:
        return 0.0
    if filter_size <= 1 or len(values) < 2:
        return values[-1]
    window = values[-filter_size:]
    return float(np.median(window))


def extract_features(
    samples: list[BufferedSample],
    baseline_median: float | None = None,
) -> dict[str, float]:
    """Compute bounded, NaN-free statistical features from a time window of samples."""
    if not samples:
        return {k: 0.0 for k in _FEATURE_KEYS}

    arr = np.array([s.rssi_dbm for s in samples], dtype=np.float64)
    mean_v = float(np.mean(arr))
    med_v = float(np.median(arr))
    std_v = float(np.std(arr)) if len(arr) >= 2 else 0.0
    var_v = float(std_v * std_v)
    sig_range = float(np.max(arr) - np.min(arr))
    p95 = float(np.percentile(arr, 95))
    p5 = float(np.percentile(arr, 5))
    trimmed = max(0.0, p95 - p5)
    mad = float(np.median(np.abs(arr - med_v)))
    mean_abs_diff = float(np.mean(np.abs(np.diff(arr)))) if len(arr) >= 2 else 0.0
    base_dev = abs(med_v - baseline_median) if baseline_median is not None else 0.0

    return {
        "mean_rssi": _safe_float(mean_v),
        "median_rssi": _safe_float(med_v),
        "std_rssi": _safe_float(std_v),
        "variance_rssi": _safe_float(var_v),
        "signal_range": _safe_float(sig_range),
        "trimmed_range": _safe_float(trimmed),
        "mean_abs_diff": _safe_float(mean_abs_diff),
        "mad": _safe_float(mad),
        "baseline_deviation": _safe_float(base_dev),
    }


class SignalDetector:
    """Calibration, feature extraction, statistical detector, and Isolation Forest."""

    def __init__(
        self,
        feature_window_sec: float = 5.0,
        median_filter_size: int = 3,
        min_noise_floor_db: float = 0.5,
        motion_threshold: float = 0.60,
        anomaly_threshold: float = 0.75,
        min_ml_windows: int = 20,
    ) -> None:
        self.feature_window_sec = feature_window_sec
        self.median_filter_size = median_filter_size
        self.min_noise_floor_db = min_noise_floor_db
        self.motion_threshold = motion_threshold
        self.anomaly_threshold = anomaly_threshold
        self.min_ml_windows = min_ml_windows

        self.calibration = CalibrationStatus()
        self._cal_samples: list[BufferedSample] = []
        self._cal_start_mono: float | None = None

        self._model: IsolationForest | None = None
        self._model_ready: bool = False
        self._active_method: DetectionMethod = "unavailable"

    def reset_calibration(self) -> CalibrationStatus:
        self.calibration = CalibrationStatus()
        self._cal_samples.clear()
        self._cal_start_mono = None
        self._model = None
        self._model_ready = False
        self._active_method = "unavailable"
        return self.calibration

    def start_calibration(
        self,
        source: DataSource,
        radio_link_id: str | None,
        now_monotonic: float,
        min_duration_sec: float,
        max_duration_sec: float,
        min_samples: int,
        quick_demo: bool = False,
    ) -> CalibrationStatus:
        self.reset_calibration()
        self._cal_start_mono = now_monotonic
        self.calibration = CalibrationStatus(
            status="calibrating",
            valid=False,
            quick_demo=quick_demo,
            source=source,
            radio_link_id=radio_link_id,
            progress_percent=0.0,
            elapsed_sec=0.0,
            min_duration_sec=min_duration_sec,
            max_duration_sec=max_duration_sec,
            valid_samples=0,
            min_samples=min_samples,
            message="Collecting empty-room baseline samples"
            + (" (Quick Demo)" if quick_demo else ""),
        )
        return self.calibration

    def feed_calibration(
        self,
        sample: BufferedSample | None,
        now_monotonic: float,
    ) -> CalibrationStatus:
        if self.calibration.status != "calibrating" or self._cal_start_mono is None:
            return self.calibration

        if sample is not None:
            self._cal_samples.append(sample)

        elapsed = max(0.0, now_monotonic - self._cal_start_mono)
        n_samples = len(self._cal_samples)
        dur_pct = min(1.0, elapsed / max(self.calibration.min_duration_sec, 0.1))
        cnt_pct = min(1.0, n_samples / max(self.calibration.min_samples, 1))
        progress = round(min(dur_pct, cnt_pct) * 100.0, 1)

        self.calibration.elapsed_sec = round(elapsed, 1)
        self.calibration.valid_samples = n_samples
        self.calibration.progress_percent = progress

        if elapsed >= self.calibration.min_duration_sec and n_samples >= self.calibration.min_samples:
            self._finalize_calibration()
            return self.calibration

        if elapsed >= self.calibration.max_duration_sec:
            self.calibration.status = "failed"
            self.calibration.valid = False
            self.calibration.progress_percent = progress
            self.calibration.message = (
                f"Insufficient valid samples ({n_samples}/{self.calibration.min_samples}) "
                f"within {self.calibration.max_duration_sec:.0f}s"
            )
            self._active_method = "unavailable"
            return self.calibration

        if elapsed >= self.calibration.min_duration_sec and n_samples < self.calibration.min_samples:
            self.calibration.message = (
                f"Extending calibration for samples ({n_samples}/{self.calibration.min_samples})"
            )
        return self.calibration

    def _finalize_calibration(self) -> None:
        feats = extract_features(self._cal_samples, baseline_median=None)
        flat = feats["std_rssi"] < 1e-6

        self.calibration.status = "ready"
        self.calibration.valid = True
        self.calibration.progress_percent = 100.0
        self.calibration.baseline_mean = feats["mean_rssi"]
        self.calibration.baseline_median = feats["median_rssi"]
        self.calibration.baseline_std = feats["std_rssi"]
        self.calibration.baseline_mad = feats["mad"]
        self.calibration.baseline_range = feats["signal_range"]
        self.calibration.flat_baseline = flat
        self.calibration.completed_at = datetime.now(UTC).isoformat()

        self._train_isolation_forest()
        if self._model_ready:
            self._active_method = "hybrid"
            self.calibration.message = "Calibration ready (statistical + Isolation Forest)"
        elif flat:
            self._active_method = "statistical"
            self.calibration.message = (
                "Calibration ready (statistical fallback; flat baseline detected)"
            )
        else:
            self._active_method = "statistical"
            self.calibration.message = "Calibration ready (statistical fallback)"

    def _build_training_windows(self) -> np.ndarray:
        """Build time-based overlapping feature windows (1s stride) for Isolation Forest."""
        if len(self._cal_samples) < 4:
            return np.empty((0, 5), dtype=np.float64)

        t_start = self._cal_samples[0].monotonic_ts
        t_end = self._cal_samples[-1].monotonic_ts
        rows: list[list[float]] = []
        cursor = t_start + self.feature_window_sec
        base_med = self.calibration.baseline_median

        while cursor <= t_end + 1e-6:
            cutoff = cursor - self.feature_window_sec
            win = [s for s in self._cal_samples if cutoff <= s.monotonic_ts <= cursor]
            if len(win) >= 2:
                f = extract_features(win, baseline_median=base_med)
                rows.append([
                    f["std_rssi"],
                    f["trimmed_range"],
                    f["mean_abs_diff"],
                    f["mad"],
                    f["baseline_deviation"],
                ])
            cursor += 1.0

        return np.array(rows, dtype=np.float64) if rows else np.empty((0, 5), dtype=np.float64)

    def _train_isolation_forest(self) -> None:
        self._model = None
        self._model_ready = False

        if self.calibration.flat_baseline:
            return

        x_train = self._build_training_windows()
        if len(x_train) < self.min_ml_windows:
            return

        if float(np.sum(np.var(x_train, axis=0))) < 1e-6:
            return

        try:
            model = IsolationForest(
                n_estimators=50,
                contamination=0.05,
                random_state=42,
            )
            model.fit(x_train)
            self._model = model
            self._model_ready = True
        except (ValueError, RuntimeError):
            self._model = None
            self._model_ready = False

    def evaluate(
        self,
        window_samples: list[BufferedSample],
        effective_hz: float,
    ) -> SignalMetrics:
        """Evaluate current signal window and return bounded SignalMetrics."""
        if not window_samples:
            return SignalMetrics(
                detection_method=self._active_method if self.calibration.valid else "unavailable",
                model_ready=self._model_ready,
                sample_count=0,
                effective_hz=effective_hz,
            )

        latest = window_samples[-1]
        raw_values = [s.rssi_dbm for s in window_samples]
        smoothed = apply_median_filter(raw_values, self.median_filter_size)
        base_med = self.calibration.baseline_median if self.calibration.valid else None
        feats = extract_features(window_samples, baseline_median=base_med)

        if not self.calibration.valid or base_med is None:
            return SignalMetrics(
                current_rssi=_safe_float(latest.rssi_dbm),
                smoothed_rssi=_safe_float(smoothed),
                measurement_type=latest.measurement_type,
                signal_quality_percent=latest.signal_quality_percent,
                mean_rssi=feats["mean_rssi"],
                median_rssi=feats["median_rssi"],
                std_rssi=feats["std_rssi"],
                variance_rssi=feats["variance_rssi"],
                signal_range=feats["signal_range"],
                trimmed_range=feats["trimmed_range"],
                mean_abs_diff=feats["mean_abs_diff"],
                mad=feats["mad"],
                baseline_deviation=0.0,
                motion_score=0.0,
                anomaly_score=0.0,
                activity_detected=False,
                detection_method="unavailable",
                model_ready=False,
                sample_count=len(window_samples),
                effective_hz=effective_hz,
            )

        base_std = self.calibration.baseline_std or 0.0
        base_mad = self.calibration.baseline_mad or 0.0
        noise_floor = max(base_std, base_mad * 1.4826, self.min_noise_floor_db)

        level_z = feats["baseline_deviation"] / noise_floor
        var_ratio = max(feats["std_rssi"], feats["mad"]) / noise_floor
        diff_ratio = feats["mean_abs_diff"] / noise_floor

        motion_raw = max((var_ratio - 1.0) * 0.45, diff_ratio * 0.5, (level_z - 1.5) * 0.25)
        motion_score = round(max(0.0, min(1.0, motion_raw)), 4)

        stat_raw = max((level_z - 1.2) / 4.5, (var_ratio - 1.1) / 3.5)
        stat_score = max(0.0, min(1.0, stat_raw))

        anomaly_score = stat_score
        method: DetectionMethod = "statistical"

        if self._model_ready and self._model is not None and len(window_samples) >= 2:
            vec = np.array(
                [[
                    feats["std_rssi"],
                    feats["trimmed_range"],
                    feats["mean_abs_diff"],
                    feats["mad"],
                    feats["baseline_deviation"],
                ]],
                dtype=np.float64,
            )
            raw_decision = float(self._model.decision_function(vec)[0])
            # decision_function < 0 indicates outlier; map [-0.25, 0.25] -> [1.0, 0.0]
            ml_score = max(0.0, min(1.0, 0.5 - (raw_decision * 2.0)))
            anomaly_score = max(stat_score, 0.5 * stat_score + 0.5 * ml_score)
            method = "hybrid"

        anomaly_score = round(max(0.0, min(1.0, anomaly_score)), 4)
        activity_detected = (
            motion_score >= self.motion_threshold
            or anomaly_score >= self.anomaly_threshold
        )

        return SignalMetrics(
            current_rssi=_safe_float(latest.rssi_dbm),
            smoothed_rssi=_safe_float(smoothed),
            measurement_type=latest.measurement_type,
            signal_quality_percent=latest.signal_quality_percent,
            mean_rssi=feats["mean_rssi"],
            median_rssi=feats["median_rssi"],
            std_rssi=feats["std_rssi"],
            variance_rssi=feats["variance_rssi"],
            signal_range=feats["signal_range"],
            trimmed_range=feats["trimmed_range"],
            mean_abs_diff=feats["mean_abs_diff"],
            mad=feats["mad"],
            baseline_deviation=feats["baseline_deviation"],
            motion_score=motion_score,
            anomaly_score=anomaly_score,
            activity_detected=activity_detected,
            detection_method=method,
            model_ready=self._model_ready,
            sample_count=len(window_samples),
            effective_hz=effective_hz,
        )
