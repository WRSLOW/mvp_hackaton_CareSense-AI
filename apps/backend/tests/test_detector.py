import math

from app.detector import SignalDetector, apply_median_filter, extract_features
from app.sensing import BufferedSample


def _make_samples(values: list[float], start_t: float = 0.0, step: float = 0.25) -> list[BufferedSample]:
    return [
        BufferedSample(
            monotonic_ts=start_t + i * step,
            wall_ts="2026-11-28T06:00:00Z",
            rssi_dbm=v,
            measurement_type="simulated",
            signal_quality_percent=80,
            sample_seq=i + 1,
        )
        for i, v in enumerate(values)
    ]


def test_median_filter_and_nan_safety() -> None:
    assert apply_median_filter([-60.0, -90.0, -61.0], 3) == -61.0
    assert apply_median_filter([-60.0, -90.0, -61.0], 1) == -61.0

    feats = extract_features([])
    assert all(not math.isnan(v) and not math.isinf(v) for v in feats.values())


def test_calibration_requires_both_duration_and_samples() -> None:
    det = SignalDetector()
    det.start_calibration(
        source="SIMULATION",
        radio_link_id="sim-link-001",
        now_monotonic=0.0,
        min_duration_sec=10.0,
        max_duration_sec=20.0,
        min_samples=25,
    )
    # 30 samples in 5s -> not enough duration yet
    for i in range(30):
        st = det.feed_calibration(_make_samples([-58.0])[0], now_monotonic=i * 0.15)
        assert st.status == "calibrating"

    # At 10.5s with >=25 samples -> ready
    st = det.feed_calibration(_make_samples([-58.0])[0], now_monotonic=10.5)
    assert st.status == "ready"
    assert st.valid is True
    assert st.flat_baseline is True
    assert det.evaluate(_make_samples([-58.0]), 4.0).detection_method == "statistical"


def test_calibration_fails_on_timeout_with_insufficient_samples() -> None:
    det = SignalDetector()
    det.start_calibration(
        source="LAPTOP_LIVE",
        radio_link_id="link-1",
        now_monotonic=0.0,
        min_duration_sec=10.0,
        max_duration_sec=15.0,
        min_samples=50,
    )
    for i in range(5):
        det.feed_calibration(_make_samples([-64.0])[0], now_monotonic=float(i))
    st = det.feed_calibration(None, now_monotonic=16.0)
    assert st.status == "failed"
    assert st.valid is False


def test_statistical_and_isolation_forest_detection() -> None:
    det = SignalDetector(feature_window_sec=5.0, min_ml_windows=10)
    det.start_calibration(
        source="SIMULATION",
        radio_link_id="sim-link-001",
        now_monotonic=0.0,
        min_duration_sec=20.0,
        max_duration_sec=40.0,
        min_samples=40,
    )
    # Feed 25s of slightly noisy normal signal at 4 Hz (100 samples)
    for i in range(100):
        val = -58.0 + ((i % 3) - 1) * 0.4
        s = BufferedSample(
            monotonic_ts=i * 0.25,
            wall_ts="2026-11-28T06:00:00Z",
            rssi_dbm=val,
            measurement_type="simulated",
            signal_quality_percent=84,
            sample_seq=i + 1,
        )
        det.feed_calibration(s, now_monotonic=i * 0.25)

    assert det.calibration.valid is True
    assert det._model_ready is True

    normal_win = _make_samples([-58.1, -57.9, -58.0, -58.2, -57.8, -58.0] * 3)
    normal_metrics = det.evaluate(normal_win, effective_hz=4.0)
    assert normal_metrics.detection_method == "hybrid"
    assert normal_metrics.activity_detected is False

    anomaly_win = _make_samples([-69.0, -64.0, -72.0, -61.0, -70.0, -65.0] * 3)
    anomaly_metrics = det.evaluate(anomaly_win, effective_hz=4.0)
    assert anomaly_metrics.activity_detected is True
    assert anomaly_metrics.anomaly_score >= 0.75
