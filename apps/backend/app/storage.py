import csv
import io
import sqlite3
from datetime import UTC, datetime
from pathlib import Path

from app.schemas import DataSource, EventRecord, ExperimentLabel, ExperimentStatus


class EventStore:
    """SQLite persistence for security events using Python standard library sqlite3."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self) -> None:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS events (
                    id TEXT PRIMARY KEY,
                    timestamp TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    description TEXT NOT NULL,
                    device_id TEXT NOT NULL,
                    data_source TEXT NOT NULL,
                    radio_link_id TEXT,
                    motion_score REAL,
                    anomaly_score REAL,
                    detection_method TEXT NOT NULL,
                    acknowledged INTEGER NOT NULL DEFAULT 0
                )
                """
            )
            conn.commit()

    def insert_event(self, event: EventRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO events (
                    id, timestamp, event_type, severity, description,
                    device_id, data_source, radio_link_id,
                    motion_score, anomaly_score, detection_method, acknowledged
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    event.id,
                    event.timestamp,
                    event.event_type,
                    event.severity,
                    event.description,
                    event.device_id,
                    event.data_source,
                    event.radio_link_id,
                    event.motion_score,
                    event.anomaly_score,
                    event.detection_method,
                    1 if event.acknowledged else 0,
                ),
            )
            conn.commit()

    def list_events(
        self,
        source: DataSource | None = None,
        limit: int = 50,
    ) -> list[EventRecord]:
        bounded_limit = max(1, min(limit, 200))
        with self._connect() as conn:
            if source is not None:
                rows = conn.execute(
                    "SELECT * FROM events WHERE data_source = ? ORDER BY timestamp DESC LIMIT ?",
                    (source, bounded_limit),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM events ORDER BY timestamp DESC LIMIT ?",
                    (bounded_limit,),
                ).fetchall()
        return [
            EventRecord(
                id=r["id"],
                timestamp=r["timestamp"],
                event_type=r["event_type"],
                severity=r["severity"],
                description=r["description"],
                device_id=r["device_id"],
                data_source=r["data_source"],
                radio_link_id=r["radio_link_id"],
                motion_score=r["motion_score"],
                anomaly_score=r["anomaly_score"],
                detection_method=r["detection_method"],
                acknowledged=bool(r["acknowledged"]),
            )
            for r in rows
        ]

    def acknowledge_event(self, event_id: str) -> bool:
        with self._connect() as conn:
            cur = conn.execute(
                "UPDATE events SET acknowledged = 1 WHERE id = ?",
                (event_id,),
            )
            conn.commit()
            return cur.rowcount > 0


class ExperimentRecorder:
    """Lightweight ground-truth labeled CSV recorder for live motion evaluation."""

    def __init__(self, output_dir: Path) -> None:
        self.output_dir = output_dir
        self.active: bool = False
        self.session_id: str | None = None
        self.current_label: ExperimentLabel = "unlabeled"
        self.rows: list[dict[str, str | float | int | bool | None]] = []

    def start(self, session_name: str | None = None) -> ExperimentStatus:
        stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
        safe_name = "".join(c for c in (session_name or "exp") if c.isalnum() or c in "-_")[:24]
        self.session_id = f"{safe_name}-{stamp}"
        self.active = True
        self.current_label = "unlabeled"
        self.rows.clear()
        return self.status()

    def set_label(self, label: ExperimentLabel) -> ExperimentStatus:
        self.current_label = label
        return self.status()

    def record(self, row: dict[str, str | float | int | bool | None]) -> None:
        if not self.active:
            return
        self.rows.append({**row, "session_id": self.session_id, "ground_truth_label": self.current_label})

    def stop(self) -> ExperimentStatus:
        if self.active and self.session_id and self.rows:
            self.output_dir.mkdir(parents=True, exist_ok=True)
            out_path = self.output_dir / f"{self.session_id}.csv"
            with out_path.open("w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=list(self.rows[0].keys()))
                writer.writeheader()
                writer.writerows(self.rows)
        self.active = False
        return self.status()

    def export_csv(self) -> str:
        if not self.rows:
            return "session_id,timestamp,source,rssi_dbm,signal_quality_percent,motion_score,anomaly_score,detection_method,activity_detected,ground_truth_label\n"
        buf = io.StringIO()
        writer = csv.DictWriter(buf, fieldnames=list(self.rows[0].keys()))
        writer.writeheader()
        writer.writerows(self.rows)
        return buf.getvalue()

    def status(self) -> ExperimentStatus:
        return ExperimentStatus(
            active=self.active,
            session_id=self.session_id,
            current_label=self.current_label,
            recorded_rows=len(self.rows),
        )
