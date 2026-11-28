# WiGuard AI — Rapid MVP Implementation Plan (M2–M8)

> **Status**: Architecture Frozen (`M1.1`)  
> **Target**: Solo Developer Hackathon MVP (~290 menit / ~5 jam)  
> **Prinsip**: KISS, YAGNI, Laptop-First, Functionality-First, Honest Intelligence.

---

## 1. Frozen Minimal Architecture & Folder Structure

Single FastAPI process + SQLite (`sqlite3` stdlib) + Single React SPA.

```text
hackaton HLM/
├── apps/
│   ├── backend/
│   │   ├── app/
│   │   │   ├── __init__.py
│   │   │   ├── main.py          # FastAPI lifespan, REST routes, WebSocket hub
│   │   │   ├── config.py        # Settings & initial thresholds
│   │   │   ├── schemas.py       # Pydantic contracts (3 data sources)
│   │   │   ├── wifi_reader.py   # Windows netsh WLAN acquisition & parser
│   │   │   ├── sensing.py       # Ingestion, source switching, rolling buffer
│   │   │   ├── detector.py      # Calibration, features, statistical + Isolation Forest
│   │   │   ├── security.py      # Away Mode, state machine, hysteresis, cooldown
│   │   │   ├── storage.py       # SQLite (sqlite3) event persistence
│   │   │   └── simulator.py     # Deterministic synthetic telemetry generator
│   │   └── tests/
│   └── frontend/
│       └── src/
│           ├── components/      # Header, SecurityStatus, Observatory2D/3D, SignalChart, SensorMetrics, DeviceStatus, EventHistory
│           ├── hooks/           # useTelemetry.ts (WebSocket + auto-reconnect)
│           ├── lib/             # api.ts, types.ts
│           ├── App.tsx
│           ├── main.tsx
│           └── index.css
├── device/
│   └── uno-q/
│       ├── app.yaml
│       ├── python/main.py       # Linux RSSI reader (iw/proc) + HTTP POST + Bridge RPC
│       └── sketch/
│           ├── sketch.ino       # Arduino_RouterBridge + 8x13 Arduino_LED_Matrix
│           └── sketch.yaml      # platform: arduino:zephyr
├── data/                        # wiguard.db (gitignored)
├── docs/
│   ├── mvp/prd.md
│   ├── IMPLEMENTATION_PLAN.md
│   ├── IMPLEMENTATION_STATUS.md
│   └── output/
└── tests/e2e/
```

---

## 2. Frozen Data Source & Telemetry Contract

Tiga sumber data independen melalui **satu** pipeline pemrosesan:
- `SIMULATION` (P0)
- `LAPTOP_LIVE` (P0)
- `ARDUINO_LIVE` (P0)

### 2.1 Unified Telemetry Input (`POST /api/telemetry`)
```json
{
  "device_id": "laptop-wifi-001",
  "timestamp": "2026-11-28T05:48:17Z",
  "source": "LAPTOP_LIVE",
  "measurement_type": "direct_rssi",
  "rssi_dbm": -64.0,
  "estimated_rssi_dbm": null,
  "signal_quality_percent": 79,
  "interface": "Wi-Fi",
  "radio_link_id": "ap-5ghz-ch149-a1b2",
  "sample_seq": 42,
  "valid": true,
  "error_reason": null
}
```
**Aturan Kontrak**:
1. `measurement_type`: `"direct_rssi" | "estimated_rssi" | "simulated"`.
2. `rssi_dbm` hanya diisi untuk pengukuran dBm langsung atau simulasi; jika hanya persentase sinyal yang tersedia, `rssi_dbm = null` dan isi `estimated_rssi_dbm`.
3. `radio_link_id`: identifier lokal non-sensitif (hash singkat dari BSSID/SSID + band/channel; **tidak pernah** mengekspos SSID/BSSID/MAC mentah).
4. **Repeated Measurements**: Nilai RSSI numerik yang sama persis (`-64.0` berulang) dengan `valid: true` dan `timestamp`/`sample_seq` baru **tetap diterima sebagai poll segar**—bukan *stale data*.
5. **Source Isolation**: Mengganti `source` atau `radio_link_id` mereset rolling buffer aktif, menonaktifkan Away Mode jika baseline target belum valid, dan **tidak pernah** mencampur data/kalibrasi. Tidak ada *silent fallback* dari `LIVE` ke `SIMULATION`.

### 2.2 Telemetry Response (untuk Arduino & Collector)
```json
{
  "accepted": true,
  "security_state": "ARMED_NORMAL",
  "led_pattern": "shield",
  "calibration_valid": true
}
```

---

## 3. API Contract Freeze

| Method | Endpoint | Request / Query | Response / Behavior |
|---|---|---|---|
| `GET` | `/api/health` | — | `{"status":"ok","active_source":...,"db_ok":true}` |
| `GET` | `/api/status` | — | Full snapshot: `source`, `security`, `calibration`, `device`, `latest_metrics` |
| `GET` | `/api/device` | — | `device_id`, `connected`, `last_seen`, `effective_hz`, `radio_link_id` |
| `POST` | `/api/telemetry` | Unified Telemetry JSON | `200` + `led_pattern`; `409` jika `source` tidak cocok active source |
| `POST` | `/api/source` | `{"source":"LAPTOP_LIVE"}` | Switch source, reset buffer, disarm jika baseline target invalid |
| `POST` | `/api/calibration/start` | `{"quick_demo":false}` | Mulai kalibrasi (`60–120s`, min `100` sampel; `quick_demo` berlabel eksplisit) |
| `POST` | `/api/calibration/reset` | — | Reset baseline milik `(source, device_id, radio_link_id)` aktif |
| `POST` | `/api/security/arm` | — | `200` jika connected & calibrated; `400/409` jika belum siap |
| `POST` | `/api/security/disarm` | — | Pindah ke `DISARMED` (atau `READY`) |
| `GET` | `/api/events` | `?source=&limit=50` | Daftar event SQLite terbaru (terpisah/terlabel `source`) |
| `POST` | `/api/events/{id}/ack` | — | Tandai `acknowledged=1` (tidak menghapus anomali yang masih berlangsung) |
| `POST` | `/api/simulation/start` | `{"scenario":"stable"}` | Aktifkan `SIMULATION` (`stable`, `noise`, `short_disturbance`, `sustained_activity`, `offline`) |
| `POST` | `/api/simulation/stop` | — | Hentikan generator simulasi |
| `WS` | `/ws/telemetry` | — | Push JSON snapshot setiap pembaruan/detik; auto-reconnect di frontend |

---

## 4. Security State Machine & Transition Test Matrix

**States**: `OFFLINE`, `CALIBRATING`, `READY`, `DISARMED`, `ARMED_NORMAL`, `ACTIVITY_DETECTED`, `ALERT`.

**Aturan Wajib**:
- `OFFLINE` menimpa semua status aman jika `monotonic_now - last_valid_monotonic > 5.0s` (dicek via background ticker meskipun tidak ada telemetri masuk).
- `ARM` ditolak jika `OFFLINE` atau kalibrasi belum valid.
- `ALERT` hanya dipicu saat `ARMED_NORMAL`/`ACTIVITY_DETECTED` dan anomali bertahan `>= alert_persistence_sec` (default 3s), dengan `alert_cooldown_sec` (default 15s) agar event tidak spam.
- `ACK` pada event hanya menandai histori telah dibaca; jika anomali masih aktif, state tidak boleh berpura-pura aman.
- Pada `ARDUINO_LIVE`, jika UNO Q gagal menghubungi backend selama `> 5s`, sketch/python lokal otomatis menampilkan pola LED `OFFLINE` (`X`).

| Current State | Event / Condition | Next State | LED Pattern |
|---|---|---|---|
| Any | `device_timeout (>5s)` or `source_switch` (no signal) | `OFFLINE` | `offline` (`X`) |
| `OFFLINE` / `READY` / `DISARMED` | `calibration/start` (device connected) | `CALIBRATING` | `calibrating` |
| `CALIBRATING` | `duration >= min_dur && samples >= 100` | `READY` | `ready` (`✓`) |
| `CALIBRATING` | `duration >= max_dur && samples < 100` | `READY` (invalid) / `DISARMED` | `idle` |
| `READY` / `DISARMED` | `security/arm` (calibrated & connected) | `ARMED_NORMAL` | `shield` |
| `ARMED_NORMAL` | `anomaly_active` (< persistence) | `ACTIVITY_DETECTED` | `activity` |
| `ACTIVITY_DETECTED` | `anomaly_active >= persistence (3s)` | `ALERT` | `alert` (`!`) |
| `ACTIVITY_DETECTED` / `ALERT` | `anomaly_cleared` (hysteresis release) | `ARMED_NORMAL` | `shield` |
| `ARMED_NORMAL` / `ACTIVITY_DETECTED` / `ALERT` | `security/disarm` | `DISARMED` | `idle` |

---

## 5. Signal Processing & AI Detection Contract

1. **Buffer & Filter**: Rolling time-based buffer (`120s` history, `5s` feature window). Raw RSSI disimpan; median filter opsional/terkonfigurasi (default `3` atau `off` untuk `LAPTOP_LIVE` ~1.58 Hz agar latensi tidak berlebihan).
2. **Features (`detector.py`)**: `mean`, `std`, `variance`, `mad`, `trimmed_range` (P95–P5), `mean_abs_diff`, `baseline_deviation`.
3. **Detection Engine**:
   - **Primary Reliable Foundation**: Robust Adaptive Statistical Threshold (deviasi terhadap median baseline + MAD/min noise floor + variabilitas + histeresis).
   - **ML Enhancement**: `IsolationForest(random_state=42, contamination=0.05, n_estimators=50)` dilatih pada feature windows normal hasil kalibrasi jika jumlah window memadai (`>= 20` window) dan varians baseline `> 0`. Catat secara jujur bahwa overlapping windows saling berkorelasi.
   - Jika syarat ML tidak terpenuhi (termasuk baseline flat/zero-variance), gunakan **Statistical Fallback** dan laporkan `detection_method = "statistical_fallback"`.

---

## 6. Testing Contract (3 Distinct Validation Stages)

1. **`SIMULATION_VALIDATION`**: Automated `pytest` + `vitest` + Playwright E2E untuk skenario deterministik: `stable`, `noise`, `short_disturbance` (tidak memicu `ALERT`), `sustained_activity` (memicu `ALERT`), `offline` timeout, `reconnection`, `source_switch` (reset baseline/disarm), `calibration_failure`, `ack`, dan `cooldown`.
2. **`LAPTOP_LIVE_VALIDATION`**: Uji akuisisi nyata `netsh` Windows, akurasi parser, `effective_hz`, kesiapan kalibrasi, serta eksperimen *still vs motion* terkontrol dengan timestamp nyata.
3. **`ARDUINO_HARDWARE_VALIDATION`** *(Pending HW)*: Uji konektivitas WiFi UNO Q ke hotspot laptop, akuisisi `iw`/`/proc/net/wireless`, HTTP telemetry, kalibrasi, eksperimen gerak nyata, LED Matrix `8x13`, putus-sambung, dan operasi offline penuh.

---

## 7. Execution Plan (M2–M8, Total 290 Menit)

### M2 — Laptop WiFi Collector & Simulation (25 menit)
- **Objective**: Implementasi kontrak telemetri, generator simulasi deterministik, dan pembaca WiFi Windows (`netsh`) non-blocking.
- **Files**: `apps/backend/app/config.py`, `schemas.py`, `wifi_reader.py`, `simulator.py`, `sensing.py`, `tests/test_sensing.py`.
- **Skills**: `fastapi`, `tdd`, `ponytail`.
- **Sequence**: Definisikan `schemas.py` & `config.py` → buat `wifi_reader.py` (async subprocess `netsh`, timeout, parser tanpa ekspos SSID/MAC) → buat `simulator.py` (5 skenario) → buat `sensing.py` (rolling buffer & source isolation) → tulis unit test.
- **Tests & AC**: `pytest` lulus untuk parser `netsh` (mocked + live check), repeated RSSI tetap valid, source switch mereset buffer.
- **Fallback**: Jika `netsh` gagal di environment tertentu, `LAPTOP_LIVE` menandai `valid: false` tanpa jatuh ke simulasi.

### M3 — Signal Processing, Calibration & AI Detection (35 menit)
- **Objective**: Pipeline fitur, kalibrasi adaptif 60–120s, deteksi statistik robust, dan Isolation Forest dengan readiness check.
- **Files**: `apps/backend/app/detector.py`, `apps/backend/tests/test_detector.py`.
- **Skills**: `tdd`, `ponytail`.
- **Sequence**: Ekstraksi 7 fitur pada window waktu → kalibrasi per `(source, device_id, radio_link_id)` → statistical threshold + min noise floor → Isolation Forest + zero-variance guard → unit tests.
- **Tests & AC**: Uji sinyal stabil vs gangguan singkat vs anomali berkelanjutan; verifikasi `detection_method` jujur saat fallback.

### M4 — FastAPI Backend & Security Engine (35 menit)
- **Objective**: State machine keamanan, penyimpanan SQLite (`sqlite3`), REST API, dan WebSocket `/ws/telemetry`.
- **Files**: `apps/backend/app/security.py`, `storage.py`, `main.py`, `tests/test_security.py`, `tests/test_api.py`.
- **Skills**: `fastapi`, `tdd`, `ponytail`.
- **Sequence**: `storage.py` (schema `events` + parameterized queries) → `security.py` (state matrix + background offline ticker) → `main.py` (endpoints + WS broadcast + background pollers) → integration tests dengan `httpx`.
- **Tests & AC**: Seluruh transisi state matrix lulus; `pytest` + `ruff` + `mypy` bersih.

### M5 — Frontend Security Dashboard (65 menit)
- **Objective**: Dashboard *Futuristic Security Observatory* gelap, fungsional, responsif, dan offline-ready.
- **Files**: `apps/frontend/src/lib/{types.ts,api.ts}`, `hooks/useTelemetry.ts`, `components/{DashboardHeader,SecurityStatus,SecurityScene,SignalChart,SensorMetrics,DeviceStatus,EventHistory}.tsx`, `App.tsx`, `index.css`.
- **Skills**: `antislop`, `antislop-ui`, `antislop-layoutmobile`, `ui-taste`.
- **Sequence**: Setup tokens & types → `useTelemetry.ts` (WS + auto-reconnect) → Header (source selector + badge LIVE/SIM) & Controls (Arm/Disarm/Calibrate) → `SignalChart` (Recharts) & `SensorMetrics` → **2D RF Field Observatory** (`SecurityScene.tsx`) → `EventHistory` & `DeviceStatus` → (opsional jika waktu cukup: layer 3D R3F dengan fallback 2D).
- **Tests & AC**: `npm run build` sukses, Vitest komponen utama lulus, tidak ada fake tracking/slop.

### M6 — Software End-to-End Validation (35 menit)
- **Objective**: Validasi E2E penuh di laptop (`SIMULATION_VALIDATION` & `LAPTOP_LIVE_VALIDATION`).
- **Files**: `tests/e2e/security.spec.ts`, `scripts/dev.ps1`, `scripts/test.ps1`.
- **Skills**: `tdd`, `ponytail-review`.
- **Sequence**: Jalankan backend + frontend → Playwright E2E (simulasi kalibrasi → arm → sustained anomaly → alert → ack → reload persistence) → uji `LAPTOP_LIVE` nyata 15–30s → catat metrik di `IMPLEMENTATION_STATUS.md`.
- **AC**: Status `SOFTWARE_VALIDATED` tercapai dengan bukti test aktual.

### M7 — Arduino UNO Q Integration (45 menit) — *Pending Hardware*
- **Objective**: Integrasi `ARDUINO_LIVE` dari Linux MPU + LED Matrix `8x13` di MCU STM32.
- **Files**: `device/uno-q/{app.yaml,python/main.py,sketch/sketch.ino,sketch/sketch.yaml}`.
- **Dependencies**: Unit fisik Arduino UNO Q & Arduino App Lab.
- **Sequence**: Uji koneksi hotspot & `iw`/`/proc/net/wireless` → implementasi `python/main.py` (HTTP POST ke laptop + `Bridge.call("set_state", pattern)`) → implementasi `sketch.ino` (pola 8x13 + local timeout `OFFLINE`) → uji putus-sambung.
- **Fallback**: Jika App Lab container membatasi `iw`, jalankan collector Python langsung di Debian host UNO Q; jika board tetap tidak tersedia, pertahankan status `BLOCKED_HARDWARE_UNAVAILABLE`.

### M8 — Hardware Validation & Demo (30 menit) — *Pending Hardware*
- **Objective**: Uji gerak nyata (H01–H13), verifikasi operasi offline penuh, dan kesiapan demo juri.
- **Contingency (20 menit)**: Buffer untuk tuning threshold pada kondisi RF ruangan demo atau menyiapkan rekaman/skenario fallback transparan.
