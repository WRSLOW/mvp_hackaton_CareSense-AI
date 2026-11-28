from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration for WiGuard AI backend."""

    model_config = SettingsConfigDict(env_prefix="WIGUARD_", extra="ignore")

    host: str = "127.0.0.1"
    port: int = 8000
    db_path: Path = Path("data/wiguard.db")
    experiment_dir: Path = Path("data/raw")
    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]

    laptop_poll_interval_sec: float = 0.2
    netsh_timeout_sec: float = 2.0
    simulation_interval_sec: float = 0.25

    calibration_min_duration_sec: float = 60.0
    calibration_max_duration_sec: float = 120.0
    calibration_min_samples: int = 100
    quick_demo_duration_sec: float = 15.0
    quick_demo_min_samples: int = 20

    feature_window_sec: float = 5.0
    history_duration_sec: float = 120.0
    median_filter_size: int = 3
    min_noise_floor_db: float = 0.5

    motion_threshold: float = 0.60
    anomaly_threshold: float = 0.75
    alert_persistence_sec: float = 3.0
    alert_cooldown_sec: float = 15.0
    device_offline_timeout_sec: float = 5.0
    allowed_device_ids: list[str] = []
