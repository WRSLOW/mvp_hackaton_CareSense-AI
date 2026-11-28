# WiGuard AI — M2–M6 Laptop-First MVP Implementation Report

> **Project**: WiGuard AI — *Beyond the Camera. Beyond the Blind Spot.*  
> **Scope**: M2–M6 Rapid Laptop-First MVP Implementation & Validation  
> **Date**: 2026-11-28  
> **Final Status**: `M2_M6_LAPTOP_MVP_READY` | `HUMAN_MOTION_VALIDATION_PENDING` | `ARDUINO_HARDWARE_VALIDATION_DEFERRED`

---

## 1. Executive Summary

Implementasi **WiGuard AI Laptop-First MVP (M2–M6)** telah selesai, terintegrasi penuh, dan tervalidasi melalui pengujian unit, integrasi API/WebSocket, komponen React, serta *browser end-to-end* (Playwright). Aplikasi berjalan secara lokal menggunakan **FastAPI + SQLite (`sqlite3`) + React/TypeScript + Three.js/Recharts** dan saat ini aktif membaca telemetri WiFi nyata (`LAPTOP_LIVE`) dari adapter `RZ616 Wi-Fi 6E 160MHz` melalui `netsh wlan show interfaces`.

---

## 2. Final Status

| Domain | Status | Evidence |
|---|---|---|
| **Software Implementation** | `M2_M6_LAPTOP_MVP_READY` | Backend 9 modul datar + Frontend SPA + `scripts/dev.ps1` & `scripts/test.ps1` selesai. |
| **Simulation Validation** | `SOFTWARE_VALIDATED` | 13/13 `pytest` + 4/4 `vitest` + 1/1 Playwright E2E (40.6s) lulus tanpa console error. |
| **Laptop Live Acquisition** | `VERIFIED_LOCAL` | `LAPTOP_LIVE` aktif di backend (`-63.0 dBm`, `79%` quality, `2.25–2.91 Hz`, `0` failed polls). |
| **Human Motion Detection** | `HUMAN_MOTION_VALIDATION_PENDING` | Eksperimen gerak manusia berlabel fisik belum dilakukan; belum ada klaim akurasi deteksi gerak. |
| **Arduino Integration** | `ARDUINO_HARDWARE_VALIDATION_DEFERRED` | M7/M8 ditunda sesuai ruang lingkup; kontrak telemetri siap menerima `ARDUINO_LIVE`. |
| **Offline Operation** | `VERIFIED_LOCAL` (deps) / `NOT_TESTED` (isolated) | Seluruh aset/dependensi lokal (tanpa CDN/Cloud API); uji isolasi jaringan penuh dilakukan saat demo. |

---

## 3. Milestone Completion

| Milestone | Scope | Status | Verification |
|---|---|---|---|
| **M2** | Laptop WiFi Collector (`netsh`) & Deterministic Simulator | `TESTED` | 6 unit tests di `test_sensing.py` lulus. |
| **M3** | Signal Processing, Adaptive Calibration, Statistical & Isolation Forest | `TESTED` | 4 unit tests di `test_detector.py` lulus. |
| **M4** | FastAPI REST/WS, Security State Machine & SQLite Storage | `TESTED` | 3 tests di `test_security.py` & `test_api.py`, `ruff`, `mypy` lulus. |
| **M5** | React Security Observatory (2D + 3D R3F), Recharts & Controls | `TESTED` | `tsc -b`, `vite build`, `eslint`, dan 4 Vitest tests lulus. |
| **M6** | Software E2E (Playwright) & Laptop Live Verification | `TESTED` | Playwright E2E lulus + verifikasi live `/api/status` pada `LAPTOP_LIVE`. |

---

## 4. Implemented Features

- **Unified 3-Source Contract (`SIMULATION`, `LAPTOP_LIVE`, `ARDUINO_LIVE` ready)** dengan isolasi buffer & baseline kalibrasi per `(source, device_id, radio_link_id)`.
- **Windows Live WiFi Poller (`wifi_reader.py`)**: Parsing `netsh wlan show interfaces`, pembedaan `direct_rssi` vs `estimated_rssi`, redaksi SSID/BSSID/MAC menjadi `radio_link_id` ter-hash, serta penanganan nilai RSSI identik berulang sebagai *fresh poll*.
- **Deterministic Simulator (`simulator.py`)**: 7 skenario (`stable`, `noise`, `short_disturbance`, `sustained_level_shift`, `sustained_variance`, `disconnected`, `reconnected`).
- **Signal Processing & AI (`detector.py`)**: Rolling buffer `120s`, median filter terkonfigurasi (`3`), 9 fitur statistik, kalibrasi adaptif (`60–120s`, min `100` sampel + mode `Quick 15s` berlabel), **Statistical Threshold** dengan `min_noise_floor_db`, dan **Isolation Forest** (`scikit-learn`, `random_state=42`) dengan *flat-baseline guard*.
- **Security State Machine & SQLite (`security.py`, `storage.py`)**: State `OFFLINE`, `CALIBRATING`, `READY`, `DISARMED`, `ARMED_NORMAL`, `ACTIVITY_DETECTED`, `ALERT` dengan persistensi `3s`, cooldown `15s`, timeout offline `5s`, dan persistensi event ke `data/wiguard.db`.
- **Dashboard & Experiment Mode (`apps/frontend/src/`)**: Header dengan badge `LIVE/SIMULATION` permanen, 2D RF Field Observatory + 3D Three.js Observatory (dengan fallback WebGL otomatis), grafik RSSI Recharts real-time, metrik sensor, Event History + Acknowledge, dan **Human Motion Experiment Mode** (label ground-truth manual + export CSV).

---

## 5. Final Architecture and Folder Structure

```text
hackaton HLM/
├── apps/
│   ├── backend/
│   │   ├── app/{__init__.py,config.py,schemas.py,wifi_reader.py,simulator.py,sensing.py,detector.py,security.py,storage.py,main.py}
│   │   └── tests/{test_sensing.py,test_detector.py,test_security.py,test_api.py}
│   └── frontend/
│       ├── playwright.config.ts
│       └── src/{App.tsx,App.test.tsx,index.css,hooks/useTelemetry.ts,lib/{api.ts,types.ts},components/{DashboardHeader,SecurityStatus,SecurityScene,SensorMetrics,SignalChart,EventHistory,DeviceStatus}.tsx}
├── data/                        # wiguard.db & raw/ (gitignored)
├── docs/{IMPLEMENTATION_PLAN.md,IMPLEMENTATION_STATUS.md,mvp/prd.md,output/M2_M6_LAPTOP_FIRST_MVP_REPORT.md}
├── scripts/{dev.ps1,test.ps1}
└── tests/e2e/security.spec.ts
```

---

## 6. Laptop WiFi Acquisition Results

- **WiFi Adapter**: MediaTek `RZ616 Wi-Fi 6E 160MHz` (`Wi-Fi`, 5 GHz, Channel 149).
- **Acquisition Method**: `netsh wlan show interfaces` via `asyncio.to_thread` non-blocking.
- **Measurement Type**: `direct_rssi` (ekspos langsung `Rssi` dalam dBm oleh Windows).
- **Observed Polling Rate**: `2.25 Hz` (pada 145 sampel) hingga `2.91 Hz` (pada 9 sampel) dengan interval polling `0.2s`.
- **Signal Readings**: `-63.0 dBm`, `Signal Quality: 79%`, `failed_polls: 0`, `repeated_values: 144/145` saat laptop diam.
- **Known Limitations**: Driver WiFi melakukan *smoothing*/kuantisasi 1 dBm saat perangkat diam sehingga nilai RSSI sering berulang identik. Hal ini membuktikan kelayakan akuisisi sinyal, bukan deteksi gerakan manusia.

---

## 7. Signal Processing and AI Results

- **Feature Extraction**: `mean_rssi`, `median_rssi`, `std_rssi`, `variance_rssi`, `signal_range`, `trimmed_range` (P95–P5), `mean_abs_diff`, `mad`, `baseline_deviation` pada window waktu `5s`.
- **Calibration**: Memvalidasi durasi minimum dan jumlah sampel minimum sebelum status `ready`.
- **Statistical & ML Readiness**: Foundation statistik selalu aktif saat terkalibrasi; `IsolationForest` hanya aktif (`detection_method: "hybrid"`) apabila jumlah window kalibrasi `>= 20` dan varians baseline `> 0`. Jika baseline flat (seperti `-63 dBm` konstan saat diam), sistem secara jujur melaporkan `detection_method: "statistical"` dan `model_ready: false`.

---

## 8. Backend Implementation

- **REST Endpoints**: `GET /api/health`, `GET /api/status`, `GET /api/device`, `POST /api/telemetry`, `POST /api/source`, `POST /api/calibration/start`, `POST /api/calibration/reset`, `POST /api/security/arm`, `POST /api/security/disarm`, `GET /api/events`, `POST /api/events/{id}/ack`, `POST /api/simulation/start`, `POST /api/simulation/stop`, `POST /api/experiment/{start,label,stop}`, `GET /api/experiment/export`.
- **WebSocket**: `WS /ws/telemetry` mengirim snapshot awal saat koneksi terbuka dan broadcast pembaruan setiap `>= 0.25s`.
- **SQLite & Background Loop**: `EventStore` di `data/wiguard.db` menggunakan parameterized SQL; background loop di `lifespan` menangani polling `LAPTOP_LIVE`, generator `SIMULATION`, dan watcher timeout `OFFLINE`.

---

## 9. Frontend Implementation

- **Observatory**: `SecurityScene.tsx` menyediakan **2D RF Field Observatory** dan **3D Wireframe Room** (`@react-three/fiber` + `@react-three/drei`) dengan `WebGLErrorBoundary` fallback otomatis ke 2D, disertai keterangan bahwa visualisasi bersifat ilustratif (tanpa fake pose/tracking).
- **Controls & Charts**: `DashboardHeader`, `SecurityStatus` (Arm/Disarm, Calibration 60s/Quick 15s, Simulation scenarios), `SensorMetrics`, `SignalChart` (Recharts), `EventHistory`, dan `DeviceStatus` (termasuk Experiment Mode).

---

## 10. Automated Test Results

| Check | Command | Result |
|---|---|---|
| Backend Pytest | `apps/backend/.venv/Scripts/python.exe -m pytest apps/backend/tests -v` | **13 passed, 0 failed** |
| Backend Ruff | `apps/backend/.venv/Scripts/python.exe -m ruff check apps/backend` | **All checks passed** |
| Backend Mypy | `apps/backend/.venv/Scripts/python.exe -m mypy apps/backend/app` | **0 issues in 10 files** |
| Frontend Build | `npm --prefix apps/frontend run build` | **Built cleanly (`tsc -b && vite build`)** |
| Frontend Lint | `npm --prefix apps/frontend run lint` | **Passed (`eslint .`)** |
| Frontend Vitest | `npx --prefix apps/frontend vitest run --root apps/frontend --environment jsdom` | **4 passed, 0 failed** |
| Playwright E2E | `npx --prefix apps/frontend playwright test --config=apps/frontend/playwright.config.ts` | **1 passed (40.6s), 0 console errors** |

---

## 11. Real WiFi Experiment Results

- **Live Acquisition**: Berhasil membaca RSSI nyata `-63.0 dBm` (`79%` quality) secara berkelanjutan pada `2.25–2.91 Hz` tanpa error polling.
- **Stationary Baseline**: Nilai RSSI pada kondisi diam cenderung stabil/flat (`-63.0 dBm` berulang).
- **Labeled Human Movement**: `HUMAN_MOTION_VALIDATION_PENDING` — belum dilakukan eksperimen gerak manusia fisik dengan ground-truth label oleh Product Owner.
- **Simulation**: Seluruh skenario (`stable`, `sustained_level_shift`, `disconnected`, dll.) tervalidasi deterministik via `pytest` dan Playwright E2E.

---

## 12. Known Issues and Blockers

1. **Port 5173 Sibuk Saat Sesi Ini**: Proses `node.exe` lain (PID `9644`) sudah menduduki `127.0.0.1:5173`, sehingga server Vite WiGuard AI berjalan di **`http://127.0.0.1:5174`**.
2. **Driver RSSI Quantization**: Nilai RSSI laptop diam sering identik berulang; perlu uji gerak fisik untuk melihat seberapa sensitif driver `RZ616` terhadap pergerakan manusia di dekat laptop/AP.
3. **Arduino UNO Q Deferred**: Perangkat fisik & App Lab belum tersedia (`ARDUINO_HARDWARE_VALIDATION_DEFERRED`).

---

## 13. How to Run

- **Menjalankan Aplikasi**: `.\scripts\dev.ps1` (atau manual: `uvicorn app.main:app --host 127.0.0.1 --port 8000` di `apps/backend` dan `npm --prefix apps/frontend run dev`).
- **Menjalankan Semua Test Software**: `.\scripts\test.ps1`
- **Menjalankan Playwright E2E**: Set `$env:NODE_PATH = "d:\Kuliah\LOMBA\hackaton HLM\apps\frontend\node_modules"` lalu `npx --prefix apps/frontend playwright test --config=apps/frontend/playwright.config.ts`.

---

## 14. Product Owner Testing Instructions (Manual WiFi Movement Experiment)

1. Buka dashboard di browser (`http://127.0.0.1:5174` saat ini) dan pastikan badge header menunjukkan **`LAPTOP LIVE`** serta `Sensor Connected`.
2. Pada panel **Device Health & Acquisition → Human Motion Experiment**, klik **Start Experiment**.
3. Klik **Mark Still / Baseline** dan diamkan ruangan selama 30–60 detik; klik **Calibrate (60s)** (atau **Quick (15s)**) hingga status menjadi **READY TO ARM**.
4. Aktifkan **Activate Away Mode**, lalu klik **Mark Human Movement** dan berjalanlah di antara laptop dan router WiFi selama ~30 detik. Amati perubahan pada grafik RSSI, `Motion Indicator` (0–1), `Anomaly Score` (0–1), dan apakah `ALERT` terpicu.
5. Klik **Mark Still / Baseline** kembali selama ~30 detik untuk mengamati pemulihan, lalu klik **Stop & Save CSV** / **Export CSV** untuk menyimpan dataset di `data/raw/`.

---

## 15. Files Created and Modified

- **Backend (`apps/backend/`)**: `app/{__init__.py,config.py,schemas.py,wifi_reader.py,simulator.py,sensing.py,detector.py,security.py,storage.py,main.py}`, `tests/{test_sensing.py,test_detector.py,test_security.py,test_api.py}`, `pyproject.toml`.
- **Frontend (`apps/frontend/`)**: `index.html`, `vite.config.ts`, `playwright.config.ts`, `src/{index.css,App.tsx,App.test.tsx,lib/types.ts,lib/api.ts,hooks/useTelemetry.ts,components/{DashboardHeader,SecurityStatus,SecurityScene,SensorMetrics,SignalChart,EventHistory,DeviceStatus}.tsx}`.
- **Scripts, E2E & Docs**: `scripts/{dev.ps1,test.ps1}`, `tests/e2e/security.spec.ts`, `docs/IMPLEMENTATION_STATUS.md`, `docs/output/M2_M6_LAPTOP_FIRST_MVP_REPORT.md`.

---

## 16. Arduino Integration Readiness

Kontrak `POST /api/telemetry` sudah mendukung `source: "ARDUINO_LIVE"` dan mengembalikan `TelemetryResponse` berisi `security_state` serta `led_pattern` (`offline`, `calibrating`, `ready`, `idle`, `shield`, `activity`, `alert`), sehingga pada M7 skrip Python Arduino UNO Q hanya perlu mengirim RSSI via HTTP dan meneruskan `led_pattern` ke MCU melalui `Arduino_RouterBridge` tanpa mengubah arsitektur backend maupun frontend.

---

## 17. Definition of Done

- [x] Backend 9 modul + `sqlite3` + WebSocket terimplementasi dan lulus `pytest` (13/13), `ruff`, `mypy`.
- [x] Frontend Observatory (2D + 3D R3F fallback) + Recharts + Experiment controls terimplementasi dan lulus `build`, `eslint`, `vitest` (4/4).
- [x] Playwright E2E lulus (1/1) terhadap backend & database nyata.
- [x] Akuisisi `LAPTOP_LIVE` nyata terverifikasi berjalan (`-63.0 dBm`, `~2.25–2.91 Hz`).
- [ ] Uji gerak manusia fisik berlabel (`HUMAN_MOTION_VALIDATION_PENDING`).
- [ ] Integrasi hardware Arduino UNO Q (`ARDUINO_HARDWARE_VALIDATION_DEFERRED`).

---

## 18. Final Recommendation

Aplikasi **siap digunakan segera** oleh Product Owner untuk melakukan eksperimen pergerakan manusia nyata menggunakan WiFi laptop (`LAPTOP_LIVE`) melalui dashboard yang sedang berjalan, sebelum melanjutkan ke **M7 (Arduino UNO Q Integration)** ketika unit hardware sudah tersedia.
