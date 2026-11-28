import asyncio
import contextlib
import time
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import (
    Depends,
    FastAPI,
    HTTPException,
    Query,
    Request,
    Response,
    WebSocket,
    WebSocketDisconnect,
)
from fastapi.middleware.cors import CORSMiddleware

from app.config import Settings
from app.detector import SignalDetector, apply_median_filter
from app.schemas import (
    CalibrationStartRequest,
    CalibrationStatus,
    DataSource,
    DeviceStatus,
    EventRecord,
    ExperimentLabelRequest,
    ExperimentStartRequest,
    ExperimentStatus,
    SignalMetrics,
    SignalPoint,
    SimulationScenario,
    SimulationStartRequest,
    SourceSwitchRequest,
    SystemStatusSnapshot,
    TelemetryIn,
    TelemetryResponse,
)
from app.security import SecurityEngine, make_event
from app.sensing import SensingManager
from app.simulator import TelemetrySimulator
from app.storage import EventStore, ExperimentRecorder
from app.wifi_reader import LaptopWiFiCollector


class ConnectionManager:
    """Manages active WebSocket telemetry subscribers."""

    def __init__(self) -> None:
        self.connections: list[WebSocket] = []

    async def connect(self, ws: WebSocket) -> None:
        await ws.accept()
        self.connections.append(ws)

    def disconnect(self, ws: WebSocket) -> None:
        if ws in self.connections:
            self.connections.remove(ws)

    async def broadcast(self, payload: dict[str, object]) -> None:
        stale: list[WebSocket] = []
        for ws in list(self.connections):
            try:
                await ws.send_json(payload)
            except (RuntimeError, OSError, WebSocketDisconnect):
                stale.append(ws)
        for ws in stale:
            self.disconnect(ws)


class WiGuardRuntime:
    """Single-process runtime coordinating sensing, detection, security, and storage."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or Settings()
        self.sensing = SensingManager(
            initial_source="LAPTOP_LIVE",
            history_duration_sec=self.settings.history_duration_sec,
            offline_timeout_sec=self.settings.device_offline_timeout_sec,
        )
        self.detector = SignalDetector(
            feature_window_sec=self.settings.feature_window_sec,
            median_filter_size=self.settings.median_filter_size,
            min_noise_floor_db=self.settings.min_noise_floor_db,
            motion_threshold=self.settings.motion_threshold,
            anomaly_threshold=self.settings.anomaly_threshold,
        )
        self.security = SecurityEngine(
            alert_persistence_sec=self.settings.alert_persistence_sec,
            alert_cooldown_sec=self.settings.alert_cooldown_sec,
        )
        self.store = EventStore(self.settings.db_path)
        self.experiment = ExperimentRecorder(self.settings.experiment_dir)
        self.collector = LaptopWiFiCollector(timeout_sec=self.settings.netsh_timeout_sec)
        self.simulator = TelemetrySimulator()
        self.simulation_running: bool = False
        self.ws_manager = ConnectionManager()
        self.latest_metrics = SignalMetrics()

    def process_telemetry(
        self,
        telemetry: TelemetryIn,
        now_monotonic: float | None = None,
    ) -> TelemetryResponse:
        mono = now_monotonic if now_monotonic is not None else time.monotonic()
        if self.settings.allowed_device_ids and telemetry.device_id not in self.settings.allowed_device_ids:
            raise HTTPException(status_code=403, detail="Device ID not authorized")

        accepted, link_changed, reject_reason = self.sensing.ingest(telemetry, now_monotonic=mono)
        if not accepted:
            if reject_reason and reject_reason.startswith("Source mismatch"):
                raise HTTPException(status_code=409, detail=reject_reason)
            # Invalid reading (e.g., WiFi disconnected) still updates state machine
            self.evaluate_tick(now_monotonic=mono)
            return TelemetryResponse(
                accepted=False,
                security_state=self.security.state,
                led_pattern=self.security.led_pattern,
                calibration_valid=self.detector.calibration.valid,
            )

        if link_changed:
            self.detector.reset_calibration()
            self.security.disarm(
                connected=True,
                calibration=self.detector.calibration,
            )
            self.store.insert_event(
                make_event(
                    "radio_link_changed",
                    "warning",
                    "Radio link berubah; kalibrasi ulang diperlukan",
                    device_id=telemetry.device_id,
                    data_source=telemetry.source,
                    radio_link_id=telemetry.radio_link_id,
                )
            )

        latest_sample = self.sensing.buffer[-1]
        if self.detector.calibration.status == "calibrating":
            prev_cal_status = self.detector.calibration.status
            cal = self.detector.feed_calibration(latest_sample, now_monotonic=mono)
            if prev_cal_status == "calibrating" and cal.status in ("ready", "failed"):
                self.store.insert_event(
                    make_event(
                        "calibration_completed" if cal.valid else "calibration_failed",
                        "info" if cal.valid else "warning",
                        cal.message,
                        device_id=telemetry.device_id,
                        data_source=telemetry.source,
                        radio_link_id=telemetry.radio_link_id,
                    )
                )

        win = self.sensing.window_samples(self.settings.feature_window_sec, now_monotonic=mono)
        self.latest_metrics = self.detector.evaluate(
            win,
            effective_hz=self.sensing.effective_hz(now_monotonic=mono),
        )

        events = self.security.evaluate(
            connected=self.sensing.is_connected(mono),
            calibration=self.detector.calibration,
            metrics=self.latest_metrics,
            now_monotonic=mono,
            device_id=telemetry.device_id,
            source=telemetry.source,
            radio_link_id=telemetry.radio_link_id,
        )
        for ev in events:
            self.store.insert_event(ev)

        if self.experiment.active:
            self.experiment.record(
                {
                    "timestamp": telemetry.timestamp.isoformat(),
                    "source": telemetry.source,
                    "rssi_dbm": latest_sample.rssi_dbm,
                    "signal_quality_percent": latest_sample.signal_quality_percent,
                    "motion_score": self.latest_metrics.motion_score,
                    "anomaly_score": self.latest_metrics.anomaly_score,
                    "detection_method": self.latest_metrics.detection_method,
                    "activity_detected": self.latest_metrics.activity_detected,
                }
            )

        return TelemetryResponse(
            accepted=True,
            security_state=self.security.state,
            led_pattern=self.security.led_pattern,
            calibration_valid=self.detector.calibration.valid,
        )

    def evaluate_tick(self, now_monotonic: float | None = None) -> None:
        """Periodic check for offline timeout and calibration max-duration timeout."""
        mono = now_monotonic if now_monotonic is not None else time.monotonic()
        connected = self.sensing.is_connected(mono)
        if self.detector.calibration.status == "calibrating":
            self.detector.feed_calibration(None, now_monotonic=mono)

        events = self.security.evaluate(
            connected=connected,
            calibration=self.detector.calibration,
            metrics=self.latest_metrics,
            now_monotonic=mono,
            device_id=self.sensing.device_id or "unknown-device",
            source=self.sensing.active_source,
            radio_link_id=self.sensing.radio_link_id,
        )
        for ev in events:
            self.store.insert_event(ev)

    def snapshot(self, now_monotonic: float | None = None) -> SystemStatusSnapshot:
        mono = now_monotonic if now_monotonic is not None else time.monotonic()
        raw_vals: list[float] = []
        history: list[SignalPoint] = []
        base_med = (
            self.detector.calibration.baseline_median
            if self.detector.calibration.valid
            else None
        )
        for s in list(self.sensing.buffer)[-120:]:
            raw_vals.append(s.rssi_dbm)
            smoothed = round(apply_median_filter(raw_vals, self.settings.median_filter_size), 3)
            history.append(
                SignalPoint(
                    timestamp=s.wall_ts,
                    raw_rssi=s.rssi_dbm,
                    smoothed_rssi=smoothed,
                    baseline_median=base_med,
                    activity_detected=self.latest_metrics.activity_detected,
                    alert_active=self.security.state == "ALERT",
                )
            )
        return SystemStatusSnapshot(
            source=self.sensing.active_source,
            simulation_scenario=(
                self.simulator.scenario if self.sensing.active_source == "SIMULATION" else None
            ),
            security_state=self.security.state,
            armed=self.security.armed,
            led_pattern=self.security.led_pattern,
            alert_message=self.security.alert_message,
            device=self.sensing.device_status(mono),
            calibration=self.detector.calibration,
            signal=self.latest_metrics,
            experiment=self.experiment.status(),
            history=history,
        )


async def _background_loop(runtime: WiGuardRuntime) -> None:
    last_broadcast = 0.0
    while True:
        try:
            source = runtime.sensing.active_source
            if source == "LAPTOP_LIVE":
                sample = await asyncio.to_thread(runtime.collector.poll_once)
                runtime.process_telemetry(sample)
                sleep_sec = runtime.settings.laptop_poll_interval_sec
            elif source == "SIMULATION" and runtime.simulation_running:
                sim_sample = runtime.simulator.next_sample()
                if sim_sample is not None:
                    runtime.process_telemetry(sim_sample)
                else:
                    runtime.evaluate_tick()
                sleep_sec = runtime.settings.simulation_interval_sec
            else:
                runtime.evaluate_tick()
                sleep_sec = 0.5

            now = time.monotonic()
            if runtime.ws_manager.connections and (now - last_broadcast) >= 0.25:
                last_broadcast = now
                await runtime.ws_manager.broadcast(runtime.snapshot(now).model_dump())

            await asyncio.sleep(sleep_sec)
        except asyncio.CancelledError:
            raise
        except Exception:  # noqa: BLE001 - keep background telemetry loop alive on transient errors
            await asyncio.sleep(0.5)


def create_app(
    settings: Settings | None = None,
    enable_background_loop: bool = True,
) -> FastAPI:
    runtime = WiGuardRuntime(settings=settings)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        app.state.runtime = runtime
        task: asyncio.Task[None] | None = None
        if enable_background_loop:
            task = asyncio.create_task(_background_loop(runtime))
        try:
            yield
        finally:
            if task is not None:
                task.cancel()
                with contextlib.suppress(asyncio.CancelledError):
                    await task

    app = FastAPI(title="WiGuard AI", version="0.1.0", lifespan=lifespan)
    app.state.runtime = runtime

    app.add_middleware(
        CORSMiddleware,
        allow_origins=runtime.settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    def get_runtime(request: Request) -> WiGuardRuntime:
        return request.app.state.runtime  # type: ignore[no-any-return]

    RuntimeDep = Annotated[WiGuardRuntime, Depends(get_runtime)]

    @app.get("/api/health")
    def health(rt: RuntimeDep) -> dict[str, object]:
        return {
            "status": "ok",
            "active_source": rt.sensing.active_source,
            "db_ok": rt.settings.db_path.exists(),
        }

    @app.get("/api/status", response_model=SystemStatusSnapshot)
    def status(rt: RuntimeDep) -> SystemStatusSnapshot:
        rt.evaluate_tick()
        return rt.snapshot()

    @app.get("/api/device", response_model=DeviceStatus)
    def device(rt: RuntimeDep) -> DeviceStatus:
        return rt.sensing.device_status()

    @app.post("/api/telemetry", response_model=TelemetryResponse)
    async def ingest_telemetry(payload: TelemetryIn, rt: RuntimeDep) -> TelemetryResponse:
        resp = rt.process_telemetry(payload)
        if rt.ws_manager.connections:
            await rt.ws_manager.broadcast(rt.snapshot().model_dump())
        return resp

    @app.post("/api/source", response_model=SystemStatusSnapshot)
    async def switch_source(payload: SourceSwitchRequest, rt: RuntimeDep) -> SystemStatusSnapshot:
        if payload.source != "SIMULATION":
            rt.simulation_running = False
        changed = rt.sensing.switch_source(payload.source)
        if changed:
            rt.detector.reset_calibration()
            rt.security.reset_for_source_switch()
            rt.latest_metrics = SignalMetrics()
        snap = rt.snapshot()
        if rt.ws_manager.connections:
            await rt.ws_manager.broadcast(snap.model_dump())
        return snap

    @app.post("/api/calibration/start", response_model=CalibrationStatus)
    async def start_calibration(
        payload: CalibrationStartRequest,
        rt: RuntimeDep,
    ) -> CalibrationStatus:
        if not rt.sensing.is_connected():
            raise HTTPException(status_code=409, detail="Cannot calibrate while device is OFFLINE")
        min_dur = (
            rt.settings.quick_demo_duration_sec
            if payload.quick_demo
            else rt.settings.calibration_min_duration_sec
        )
        min_samp = (
            rt.settings.quick_demo_min_samples
            if payload.quick_demo
            else rt.settings.calibration_min_samples
        )
        cal = rt.detector.start_calibration(
            source=rt.sensing.active_source,
            radio_link_id=rt.sensing.radio_link_id,
            now_monotonic=time.monotonic(),
            min_duration_sec=min_dur,
            max_duration_sec=rt.settings.calibration_max_duration_sec,
            min_samples=min_samp,
            quick_demo=payload.quick_demo,
        )
        rt.security.disarm(connected=True, calibration=cal)
        rt.store.insert_event(
            make_event(
                "calibration_started",
                "info",
                cal.message,
                device_id=rt.sensing.device_id or "unknown-device",
                data_source=rt.sensing.active_source,
                radio_link_id=rt.sensing.radio_link_id,
            )
        )
        if rt.ws_manager.connections:
            await rt.ws_manager.broadcast(rt.snapshot().model_dump())
        return cal

    @app.post("/api/calibration/reset", response_model=CalibrationStatus)
    async def reset_calibration(rt: RuntimeDep) -> CalibrationStatus:
        cal = rt.detector.reset_calibration()
        rt.security.disarm(connected=rt.sensing.is_connected(), calibration=cal)
        if rt.ws_manager.connections:
            await rt.ws_manager.broadcast(rt.snapshot().model_dump())
        return cal

    @app.post("/api/security/arm", response_model=SystemStatusSnapshot)
    async def arm_security(rt: RuntimeDep) -> SystemStatusSnapshot:
        ok, err = rt.security.arm(rt.sensing.is_connected(), rt.detector.calibration)
        if not ok:
            raise HTTPException(status_code=409, detail=err or "Unable to arm")
        rt.store.insert_event(
            make_event(
                "away_mode_activated",
                "info",
                "Away Mode diaktifkan",
                device_id=rt.sensing.device_id or "unknown-device",
                data_source=rt.sensing.active_source,
                radio_link_id=rt.sensing.radio_link_id,
            )
        )
        snap = rt.snapshot()
        if rt.ws_manager.connections:
            await rt.ws_manager.broadcast(snap.model_dump())
        return snap

    @app.post("/api/security/disarm", response_model=SystemStatusSnapshot)
    async def disarm_security(rt: RuntimeDep) -> SystemStatusSnapshot:
        rt.security.disarm(rt.sensing.is_connected(), rt.detector.calibration)
        rt.store.insert_event(
            make_event(
                "away_mode_deactivated",
                "info",
                "Away Mode dinonaktifkan",
                device_id=rt.sensing.device_id or "unknown-device",
                data_source=rt.sensing.active_source,
                radio_link_id=rt.sensing.radio_link_id,
            )
        )
        snap = rt.snapshot()
        if rt.ws_manager.connections:
            await rt.ws_manager.broadcast(snap.model_dump())
        return snap

    @app.get("/api/events", response_model=list[EventRecord])
    def list_events(
        rt: RuntimeDep,
        source: Annotated[DataSource | None, Query()] = None,
        limit: Annotated[int, Query(ge=1, le=200)] = 50,
    ) -> list[EventRecord]:
        return rt.store.list_events(source=source, limit=limit)

    @app.post("/api/events/{event_id}/ack")
    def acknowledge_event(event_id: str, rt: RuntimeDep) -> dict[str, object]:
        ok = rt.store.acknowledge_event(event_id)
        if not ok:
            raise HTTPException(status_code=404, detail="Event not found")
        return {"acknowledged": True, "id": event_id}

    @app.post("/api/simulation/start", response_model=SystemStatusSnapshot)
    async def start_simulation(
        payload: SimulationStartRequest,
        rt: RuntimeDep,
    ) -> SystemStatusSnapshot:
        scenario: SimulationScenario = payload.scenario
        if rt.sensing.active_source != "SIMULATION":
            rt.sensing.switch_source("SIMULATION")
            rt.detector.reset_calibration()
            rt.security.reset_for_source_switch()
            rt.latest_metrics = SignalMetrics()
        rt.simulator.set_scenario(scenario)
        rt.simulation_running = True
        first = rt.simulator.next_sample()
        if first is not None:
            rt.process_telemetry(first)
        else:
            rt.evaluate_tick()
        snap = rt.snapshot()
        if rt.ws_manager.connections:
            await rt.ws_manager.broadcast(snap.model_dump())
        return snap

    @app.post("/api/simulation/stop", response_model=SystemStatusSnapshot)
    async def stop_simulation(rt: RuntimeDep) -> SystemStatusSnapshot:
        rt.simulation_running = False
        snap = rt.snapshot()
        if rt.ws_manager.connections:
            await rt.ws_manager.broadcast(snap.model_dump())
        return snap

    @app.post("/api/experiment/start", response_model=ExperimentStatus)
    def start_experiment(payload: ExperimentStartRequest, rt: RuntimeDep) -> ExperimentStatus:
        return rt.experiment.start(payload.session_name)

    @app.post("/api/experiment/label", response_model=ExperimentStatus)
    def label_experiment(payload: ExperimentLabelRequest, rt: RuntimeDep) -> ExperimentStatus:
        if not rt.experiment.active:
            raise HTTPException(status_code=409, detail="No active experiment session")
        return rt.experiment.set_label(payload.label)

    @app.post("/api/experiment/stop", response_model=ExperimentStatus)
    def stop_experiment(rt: RuntimeDep) -> ExperimentStatus:
        return rt.experiment.stop()

    @app.get("/api/experiment/export")
    def export_experiment(rt: RuntimeDep) -> Response:
        csv_text = rt.experiment.export_csv()
        return Response(
            content=csv_text,
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=wiguard_experiment.csv"},
        )

    @app.websocket("/ws/telemetry")
    async def ws_telemetry(ws: WebSocket) -> None:
        rt: WiGuardRuntime = ws.app.state.runtime
        await rt.ws_manager.connect(ws)
        try:
            await ws.send_json(rt.snapshot().model_dump())
            while True:
                await ws.receive_text()
        except WebSocketDisconnect:
            rt.ws_manager.disconnect(ws)
        except (RuntimeError, OSError):
            rt.ws_manager.disconnect(ws)

    return app


app = create_app()
