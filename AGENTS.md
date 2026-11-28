# AGENTS.md — WiGuard AI Project Instructions

> **WiGuard AI** — *Beyond the Camera. Beyond the Blind Spot.*  
> Solo-developer 5-hour Hackathon MVP. Ikuti **KISS**, **YAGNI**, **Functionality-First**, dan **Honest Intelligence**.

## 1. Arsitektur & Batasan Struktur
- **Backend**: Single FastAPI app (`apps/backend/app/`), modul datar tanpa nested service/repository layer:
  `main.py`, `config.py`, `schemas.py`, `wifi_reader.py`, `sensing.py`, `detector.py`, `security.py`, `storage.py`, `simulator.py`.
- **Database**: Satu SQLite lokal (`data/wiguard.db`) via `sqlite3` Python standard library dengan parameterized queries.
- **Frontend**: Single-page React + TypeScript + Vite (`apps/frontend/src/`), tanpa React Router, tanpa folder abstraksi berlebih.
- **Device**: `device/uno-q/` mengikuti pola minimal `app.yaml` + `python/main.py` + `sketch/sketch.ino` (`Arduino_RouterBridge` + `Arduino_LED_Matrix` 8x13).
- **Offline-First**: Jangan gunakan CDN eksternal, Google Fonts, atau Cloud AI API.

## 2. Integritas Data & 3-Source Architecture
- Dukung tepat **3 sumber data**: `SIMULATION`, `LAPTOP_LIVE`, `ARDUINO_LIVE` melalui satu unified telemetry contract dan satu detection pipeline.
- **Dilarang keras**:
  - Mengalihkan `LIVE` ke `SIMULATION` secara diam-diam.
  - Mencampur data atau baseline kalibrasi antar sumber (`SIMULATION` ≠ `LAPTOP_LIVE` ≠ `ARDUINO_LIVE`) atau antar `radio_link_id`.
  - Mengganti pembacaan gagal dengan angka acak/palsu.
  - Memperlakukan nilai RSSI numerik yang identik berulang sebagai *stale data* secara otomatis (pisahkan *fresh poll* vs *acquisition error* vs *timeout*).
  - Menyajikan `motion_score` / `anomaly_score` sebagai probabilitas keberadaan manusia atau penyusup.
  - Menampilkan *fake human pose/tracking/coordinates* di UI.
- **Privasi**: Jangan pernah log atau ekspos SSID mentah, BSSID, MAC address, atau token. Gunakan `radio_link_id` ter-hash/non-sensitif.

## 3. Agent Skills yang Digunakan
- **Backend**: `fastapi` (gunakan `Annotated`, `Depends`, lifespan bersih), `tdd`, `ponytail`.
- **Frontend**: `antislop`, `antislop-ui`, `antislop-layoutmobile`, `ui-taste` (observatory gelap, tanpa slop/gradient/glow berlebih, 2D dulu baru 3D).
- **Review & Hygiene**: `ponytail-review`, `antislop-code`, `improve-codebase-architecture`.

## 4. Perintah Verifikasi Standar
- **Backend Python**: `apps/backend/.venv/Scripts/python.exe -m pytest apps/backend/tests`
- **Backend Lint/Type**: `apps/backend/.venv/Scripts/python.exe -m ruff check apps/backend` & `mypy apps/backend/app`
- **Frontend Test/Build**: `npm --prefix apps/frontend run build`, `npx --prefix apps/frontend vitest run`
- **Jangan** laporkan tes lulus jika belum dijalankan setelah edit terakhir, dan **jangan** klaim `HARDWARE_VALIDATED` tanpa uji fisik Arduino UNO Q.
