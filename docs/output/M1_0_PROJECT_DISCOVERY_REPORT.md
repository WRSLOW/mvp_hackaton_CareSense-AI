# M1.0 — WiGuard AI Project Discovery Report

> **Project**: WiGuard AI — *Beyond the Camera. Beyond the Blind Spot.*  
> **Phase**: M1.0 — Project Discovery, PRD Comprehension & Technical Audit  
> **Date**: 2026-11-28  
> **Overall Readiness Status**: `M1_0_READY_FOR_IMPLEMENTATION_PLANNING`

---

## 1. Executive Summary

WiGuard AI adalah sistem keamanan rumah berbasis **WiFi Sensing (RSSI)** dan **AI/Statistical Anomaly Detection** yang dirancang sebagai lapisan keamanan pendamping CCTV (*complementary security layer*) untuk rumah yang ditinggalkan saat mudik, liburan, atau perjalanan dinas. MVP ditargetkan untuk dikerjakan oleh **solo developer dalam ~5 jam** menggunakan arsitektur monorepo sederhana (FastAPI + SQLite + React/TypeScript + Arduino UNO Q).

### Temuan Utama & Kesiapan Saat Ini
| Area | Status | Ringkasan Bukti |
|---|---|---|
| **Product & PRD** | `DOCUMENTED` | PRD lengkap tersedia di [prd.md](file:///d:/Kuliah/LOMBA/hackaton%20HLM/docs/mvp/prd.md) (2.519 baris), namun belum mencakup klarifikasi *Laptop-First Development* (`SIMULATION`, `LAPTOP_LIVE`, `ARDUINO_LIVE`). |
| **Repository State** | `VERIFIED_LOCAL` | Struktur folder utama sudah dibuat, tetapi `apps/backend/app`, `device/uno-q`, `scripts`, dan `tests/e2e` masih kosong; `apps/frontend` masih berupa template starter Vite + React. |
| **Backend Environment** | `VERIFIED_LOCAL` | Python `3.12.0` dan `.venv` lengkap dengan 47 paket (`fastapi==0.165.0`, `scikit-learn==1.9.1`, `scipy==1.18.1`, `numpy==2.5.5`, `pytest==9.2.0`, `ruff==0.17.6`, `mypy==2.4.1`). Catatan: `uv` CLI dan `pip` di `.venv` tidak tersedia. |
| **Frontend Environment** | `VERIFIED_LOCAL` | Node `v24.21.0`, NPM `11.9.0`, dan seluruh dependensi (`react@19.3.1`, `three@0.187.0`, `@react-three/fiber@9.8.2`, `recharts@3.11.2`, `zustand@5.1.0`, `vitest@5.1.2`, `@playwright/test@1.65.1`) terinstal di `node_modules`. |
| **Laptop WiFi Sensing** | `VERIFIED_LOCAL` | Adapter fisik **RZ616 Wi-Fi 6E 160MHz** (MediaTek) aktif & terhubung. `netsh wlan show interfaces` mengekspos **Signal (%) dan Rssi (dBm) langsung**. Uji sampling 15 detik menunjukkan latensi polling ~122–248 ms (~1.58 Hz pada interval 500 ms) dengan pembacaan RSSI yang mengalami *driver smoothing/quantization* (`-64 dBm` konstan pada kondisi diam). |
| **Arduino UNO Q** | `BLOCKED` | Perangkat fisik belum tersedia di mesin saat audit (`BLOCKED_HARDWARE_UNAVAILABLE`). Pola integrasi WiFi (`iw`/`/proc/net/wireless`) dan LED Matrix (`8x13` via `Arduino_RouterBridge`) terverifikasi dari referensi lokal. |

### Risiko Kritis & Rekomendasi Utama
1. **Driver Smoothing & Kuantisasi RSSI**: Pada uji laptop, `netsh` menampilkan `-64 dBm` konstan selama 25 sampel sementara `Signal` bergerak `79%–80%`. Sistem harus menangani *repeated/stale readings* dan tidak bergantung pada varians semata tanpa *level-shift* atau fallback statistik.
2. **Ketiadaan Hardware UNO Q Saat Awal Development**: Wajib menerapkan arsitektur *3-source telemetry* (`SIMULATION`, `LAPTOP_LIVE`, `ARDUINO_LIVE`) dengan pemisahan kalibrasi dan riwayat yang ketat agar software 100% dapat dibangun dan diuji sebelum board tiba.
3. **Batas Waktu 5 Jam (Solo Developer)**: Prioritaskan seluruh fitur **P0** (Ingestion, Calibration, Statistical Fallback + Isolation Forest, Away Mode, State Machine, REST + WebSocket, SQLite, Dashboard 2D + RSSI Chart + Event History). Jadikan 3D Three.js (**P1**) sebagai *progressive enhancement* setelah jalur inti P0 lulus uji.

---

## 2. Discovery Scope and Methodology

Audit ini dilakukan secara **read-only dan non-destruktif** tanpa mengubah kode sumber, dependensi, konfigurasi jaringan, atau repositori referensi.

### Cakupan Inspeksi
- **Dokumen Produk**: [prd.md](file:///d:/Kuliah/LOMBA/hackaton%20HLM/docs/mvp/prd.md) (dibaca penuh baris 1–2519) dan [README.md](file:///d:/Kuliah/LOMBA/hackaton%20HLM/README.md).
- **Konfigurasi & Lingkungan**: [.gitignore](file:///d:/Kuliah/LOMBA/hackaton%20HLM/.gitignore), [.mcp.json](file:///d:/Kuliah/LOMBA/hackaton%20HLM/.mcp.json), [pyproject.toml](file:///d:/Kuliah/LOMBA/hackaton%20HLM/apps/backend/pyproject.toml), [package.json](file:///d:/Kuliah/LOMBA/hackaton%20HLM/apps/frontend/package.json), [App.tsx](file:///d:/Kuliah/LOMBA/hackaton%20HLM/apps/frontend/src/App.tsx), dan [vite.config.ts](file:///d:/Kuliah/LOMBA/hackaton%20HLM/apps/frontend/vite.config.ts).
- **Skills Agen**: Direktori `.agent/skills/`, `.agents/skills/`, `.claude/skills/`, `.codex/skills/`.
- **Repositori Referensi Lokal**: `references/ruview`, `references/if-i-wi-fi`, dan `references/arduino-app-bricks-examples`.
- **Diagnostik Sistem**: Versi tool (`git`, `node`, `npm`, `python`, `uv`), status paket `.venv` dan `node_modules`, diagnostik adapter WiFi Windows (`netsh`, `Get-NetAdapter`), serta eksperimen sampling RSSI non-destruktif selama ~15.8 detik (25 sampel).

---

## 3. Product Understanding

- **Problem**: Sistem CCTV konvensional memiliki *blind spot* visual, terhalang objek fisik, berbiaya tinggi jika menambah kamera, dan memunculkan kekhawatiran privasi. Saat rumah ditinggalkan (mudik/dinas), pemilik rumah membutuhkan deteksi dini indikasi aktivitas di luar jangkauan kamera.
- **Solution**: WiGuard AI memanfaatkan perubahan kekuatan sinyal WiFi (**RSSI**) akibat efek *multipath* dan atenuasi tubuh manusia, diproses dengan *signal processing* dan *anomaly detection* untuk menghasilkan peringatan keamanan dan menyalakan indikator LED Matrix pada Arduino UNO Q.
- **Target Users**:
  - *Primary*: Pemilik rumah yang meninggalkan rumah saat mudik/perjalanan dinas dan sudah memiliki WiFi serta CCTV.
  - *Secondary*: Pemilik toko, gudang, kontrakan, atau kantor kecil.
- **Value Proposition**: Lapisan keamanan tambahan **tanpa kamera tambahan**, **tanpa wearable**, **privacy-friendly**, **offline-capable (local-first)**, dan memanfaatkan infrastruktur WiFi yang sudah ada.
- **MVP Objectives**: Membuktikan alur *end-to-end* dari akuisisi RSSI nyata → kalibrasi baseline → deteksi anomali → state machine Away Mode → dashboard real-time + penyimpanan SQLite → indikator LED Matrix UNO Q.
- **Product Boundaries (Out of Scope)**: Tidak melakukan *human pose estimation*, pelacakan koordinat tubuh 3D presisi, identifikasi individu/wajah, klasifikasi pencuri vs penghuni, deteksi orang diam secara andal di luar jalur link, deteksi vital signs (napas/detak jantung), maupun integrasi RTSP/ONVIF penuh atau cloud/WhatsApp.

---

## 4. PRD Requirements Analysis

### 4.1 P0 & P1 Requirements Summary
- **P0 (Core — Wajib untuk MVP)**:
  - `F01/FR-01` Device Connectivity & Offline Timeout (5s)
  - `F02/FR-02` Real-time RSSI Acquisition (target 2–5 Hz, validasi & timestamp)
  - `F03/FR-03` Signal Monitoring (current, mean, std, variance, range, motion & anomaly score)
  - `F04/FR-04` Environment Calibration (default 60s, min 100 valid samples, no auto-update saat alarm)
  - `F05/FR-05` Motion Indicator (skor 0–1)
  - `F06/FR-06` AI Anomaly Detection (Isolation Forest + Adaptive Threshold Fallback)
  - `F07/FR-07` Away Mode (Arm/Disarm, hanya aktif jika sensor & kalibrasi siap)
  - `F08/FR-08` Security Decision Engine (`OFFLINE`, `CALIBRATING`, `READY`, `ARMED_NORMAL`, `ACTIVITY_DETECTED`, `ALERT`, `DISARMED`)
  - `F09` Real-time Security Dashboard & `F10/FR-09` Security Alert (persistence, cooldown 15s, acknowledge)
  - `F11/FR-10` LED Matrix Indicator pada Arduino UNO Q
  - `F12/FR-11` Event History di SQLite (`data/wiguard.db`)
  - `F13` Device Health Monitoring
- **P1 (Enhanced — Setelah P0 Stabil)**:
  - `F14/FR-12` 3D Security Observatory (Three.js, wajib ada fallback 2D jika WebGL tidak tersedia)
  - `F15/FR-13` CCTV Support (external link / placeholder verifikasi)
  - `F16` CSV Event Export
  - `F17/FR-14` Explicit Simulation Mode

### 4.2 Requirements Traceability
| Requirement | Backend Module | Frontend Component | Device Component |
|---|---|---|---|
| FR-01, FR-02, F13 | `sensing.py`, `schemas.py`, `main.py` | `DeviceStatus.tsx`, `DashboardHeader.tsx` | `device/uno-q/python/main.py` |
| FR-03, FR-04 | `sensing.py`, `detector.py` | `SignalChart.tsx`, `SensorMetrics.tsx` | RSSI collector |
| FR-05, FR-06 | `detector.py` | `SensorMetrics.tsx` | Optional edge / laptop fallback |
| FR-07, FR-08, FR-09 | `security.py`, `main.py` | `SecurityStatus.tsx` | Telemetry response (`led_pattern`) |
| FR-10 | `main.py` (`led_pattern` mapping) | `SecurityStatus.tsx` | `sketch.ino` (`Arduino_LED_Matrix`) |
| FR-11, F16 | `storage.py` (`data/wiguard.db`) | `EventHistory.tsx` | — |
| FR-12, FR-13, FR-14 | `simulator.py`, `config.py` | `SecurityScene.tsx`, `App.tsx` | — |

### 4.3 Ambiguitas, Kontradiksi & Kekurangan PRD
1. **Penomoran Fitur vs FR Tidak Konsisten**: Tabel Scope Section 7.1 mencantumkan `F01–F17` (17 item), sedangkan Section 13 hanya merinci `FR-01–FR-14` (misal `FR-09` di Section 13 adalah Security Alert, sedangkan di 7.1 `F09` adalah Dashboard dan `F10` adalah Alert; `F16` CSV Export tidak memiliki rincian `FR`).
2. **Prioritas Simulation Mode**: Di Section 7.1 `F17` (Simulation Mode) berstatus **P1**, padahal untuk pengembangan tanpa Arduino (*Laptop-First*), simulasi dan sumber data laptop bersifat kritis sejak awal.
3. **Konflik Target Sampling Rate vs Kalibrasi**: `FR-04` mensyaratkan minimal **100 sampel valid dalam 60 detik** (~1.67 Hz). Ini tercapai dengan `netsh` (~1.58 Hz pada interval 500 ms, atau ~5 Hz tanpa jeda 500 ms), namun *driver smoothing* dapat menghasilkan nilai identik berulang. Perlu klarifikasi apakah sampel duplikat dihitung sebagai sampel kalibrasi valid.
4. **Ketidaksesuaian Nama File PRD**: PRD merujuk `docs/PRD.md`, sedangkan file aktual berada di `docs/mvp/prd.md`. `README.md` root masih bertuliskan `# mvp_hackaton_CareSense-AI` (nama proyek lama).

### 4.4 Klarifikasi Product Owner: Laptop-First Development
Klarifikasi PO tentang **3 sumber data independen** (`SIMULATION`, `LAPTOP_LIVE`, `ARDUINO_LIVE`) **belum tercantum secara eksplisit di `docs/mvp/prd.md`** (PRD saat ini hanya membedakan `live` dari Arduino vs `simulation`).
- **Kebutuhan yang harus dimasukkan ke fase perencanaan berikutnya (M1.1)**:
  - Kontrak telemetri terpadu dengan field `source` (`SIMULATION | LAPTOP_LIVE | ARDUINO_LIVE`) dan pembedaan `rssi_dbm` (langsung) vs `estimated_rssi_dbm` (estimasi).
  - Isolasi baseline kalibrasi per `(source, device_id, radio_link/interface)` — kalibrasi laptop **tidak boleh** dipakai ulang untuk Arduino.
  - Tidak ada *silent fallback* dari `LIVE` ke `SIMULATION`, dan pembacaan gagal tidak boleh diisi nilai palsu.
  - Catatan penting: Hotspot laptop sendiri **tidak dapat** menjadi link sensing mandiri untuk `LAPTOP_LIVE` jika laptop tidak terhubung ke Access Point eksternal.

---

## 5. Current Repository Inventory

| Path | Status | Detail Observasi |
|---|---|---|
| `apps/backend/app/` | `VERIFIED_LOCAL` | Direktori ada, **kosong** (belum ada kode Python). |
| `apps/backend/tests/` | `VERIFIED_LOCAL` | Direktori ada, **kosong**. |
| `apps/backend/.venv/` | `VERIFIED_LOCAL` | Virtual environment Python 3.12 sudah terinisialisasi. |
| `apps/backend/pyproject.toml` & `uv.lock` | `VERIFIED_LOCAL` | Tersedia; dependensi sudah terdefinisi dan terpasang di `.venv`. |
| `apps/frontend/src/` | `VERIFIED_LOCAL` | Masih berupa **starter template Vite + React** (`App.tsx` berisi counter default). |
| `apps/frontend/dist/` | `VERIFIED_LOCAL` | Hasil build template Vite sudah ada. |
| `device/uno-q/` | `VERIFIED_LOCAL` | Direktori ada, **kosong** (belum ada `app.yaml`, `python/`, `sketch/`). |
| `data/raw/`, `data/processed/`, `models/`, `scripts/`, `tests/e2e/` | `VERIFIED_LOCAL` | Semua direktori ada, **kosong**. |
| `docs/mvp/prd.md` & `docs/output/` | `VERIFIED_LOCAL` | `prd.md` lengkap; `docs/output` siap untuk laporan ini. |
| `.git/` & `.gitignore` | `VERIFIED_LOCAL` | Git terinisialisasi; `.venv/`, `node_modules/`, `dist/`, `*.db`, `references/`, `.setup-backup/` sudah di-ignore dengan benar. |
| `references/` | `VERIFIED_LOCAL` | Ketiga repo referensi (`ruview`, `if-i-wi-fi`, `arduino-app-bricks-examples`) tersedia lokal. |

**Evaluasi Struktur**: Tidak ada duplikasi dependensi di root. Struktur monorepo sudah sesuai prinsip solo developer (sederhana, tanpa microservices).

---

## 6. Development Environment Audit

### 6.1 Tool Versions
| Tool | Status | Versi / Lokasi |
|---|---|---|
| Git | `VERIFIED_LOCAL` | `2.56.1.windows.1` |
| Node.js | `VERIFIED_LOCAL` | `v24.21.0` |
| NPM | `VERIFIED_LOCAL` | `11.9.0` |
| Python | `VERIFIED_LOCAL` | `3.12.0` (`apps/backend/.venv/Scripts/python.exe`) |
| UV | `NOT_AVAILABLE` | Perintah `uv` tidak ditemukan di `PATH` PowerShell saat ini. |
| Arduino App Lab | `NOT_AVAILABLE` | Perintah `arduino*` tidak ditemukan di `PATH` PowerShell. |

### 6.2 Dependency Availability
- **Backend (`apps/backend/.venv`)** — `VERIFIED_LOCAL` via `importlib.metadata`:
  - `fastapi==0.165.0`, `uvicorn==0.54.0`, `pydantic==2.14.4`, `pydantic-settings==2.16.3`, `python-dotenv==1.2.4`
  - `numpy==2.5.5`, `scipy==1.18.1`, `scikit-learn==1.9.1`, `joblib==1.6.0`
  - `httpx==0.29.0`, `websockets==17.4`, `aiosqlite==0.22.1`, `SQLAlchemy==2.1.9`
  - Dev/QA: `pytest==9.2.0`, `pytest-asyncio==1.5.0`, `pytest-cov==7.1.0`, `ruff==0.17.6`, `mypy==2.4.1`
  - *Catatan*: `pip` tidak terpasang di dalam `.venv` (`No module named pip`), hal yang normal untuk venv buatan `uv`, tetapi seluruh runtime & dev packages sudah lengkap.
- **Frontend (`apps/frontend/node_modules`)** — `VERIFIED_LOCAL` via `npm list --depth=0`:
  - `react@19.3.1`, `react-dom@19.3.1`, `typescript@6.0.3`, `vite@8.4.0`, `tailwindcss@4.3.5`, `@tailwindcss/vite@4.3.5`
  - `three@0.187.0`, `@react-three/fiber@9.8.2`, `@react-three/drei@10.7.9`, `@types/three@0.187.0`
  - `framer-motion@14.14.0`, `recharts@3.11.2`, `lucide-react@1.82.0`, `zustand@5.1.0`, `axios@1.21.1`
  - Dev/QA: `vitest@5.1.2`, `@playwright/test@1.65.1`, `@testing-library/react@16.3.3`, `jsdom@31.0.1`, `eslint@10.16.0`
- **Offline Readiness**: `VERIFIED_LOCAL` — Seluruh paket backend dan frontend sudah terpasang lokal di `.venv` dan `node_modules`. Tidak perlu mengunduh font/CDN eksternal jika menggunakan system font / lokal CSS.

---

## 7. Available Agent Skills

Inspeksi pada `.agent/skills/`, `.agents/skills/`, `.claude/skills/`, dan `.codex/skills/` menunjukkan dua kelompok skill:
1. **Skill Duplikat Lintas Direktori**: 11 skill `devrelay-*` (`devrelay-challenges`, `devrelay-community-wisdom`, `devrelay-knowledge`, `devrelay-mlh-organizer-applications`, `devrelay-mlh-submissions`, `devrelay-navigator`, `devrelay-offers`, `devrelay-organizing`, `devrelay-publishing`, `devrelay-sessions`, `devrelay-sponsor-skills`) terpasang identik di keempat folder host (`.agent`, `.agents`, `.claude`, `.codex`). Terkait submission hackathon jika dibutuhkan di akhir (M8).
2. **Skill Teknis Relevan di `.agents/skills/`** (untuk milestone berikutnya):
   - `fastapi` — Konvensi FastAPI modern (`Annotated`, `Depends`, streaming/WebSocket, serving frontend).
   - `tdd` — Siklus *red-green-refactor* pada *public seams* untuk unit/integration tests.
   - `antislop`, `antislop-ui`, `antislop-layoutmobile`, `antislop-code`, `ui-taste` — Menjaga UI tetap fungsional, responsif, dan bebas dari *generic AI slop*.
   - `ponytail` (beserta `ponytail-review`, `ponytail-audit`) — Menjaga solusi tetap minimal (*KISS/YAGNI*) untuk solo developer.
   - `improve-codebase-architecture` — Audit/penyederhanaan modul jika diperlukan.
   - *Tidak relevan untuk coding MVP*: `caveman`, `ponytail-gain`, `ponytail-help`.

---

## 8. Open-Source Reference Analysis

### 8.1 RuView (`references/ruview`)
- **Commit Hash**: `20fba4d97bb718f3f5a8e165ad810442d481443e` (`2026-11-25`)
- **License**: MIT License (`references/ruview/LICENSE`, Copyright 2024 rUv)
- **Status Lokal**: `VERIFIED_LOCAL` — Repositori menggunakan **sparse checkout** dan hanya berisi file root (`README.md`, `LICENSE`, `NOTICE`, `PROOF.md`, `pyproject.toml`, `requirements.txt`, dll.). Subdirektori kode sumber seperti `ui/`, `v2/`, dan `firmware/` **tidak tersedia secara lokal**.
- **Klasifikasi Kapabilitas**:
  - *Membutuhkan CSI & Multi-Device (ESP32 Mesh)*: Pose estimation 17 keypoints, deteksi pernapasan & detak jantung, pelacakan multi-ruangan, RF fingerprinting. **Tidak dapat direproduksi** dengan 1 laptop + 1 UNO Q berbasis RSSI.
  - *Relevan untuk WiGuard AI*: Arah visual dashboard *Security Observatory* (berdasarkan dokumentasi `README.md`), prinsip *governed evidence* (tidak mengklaim metrik unvalidated), dan pemisahan jelas antara RSSI vs CSI.

### 8.2 If-I-Wi-Fi (`references/if-i-wi-fi`)
- **Commit Hash**: `a6c2c5f1d6f33db9346dede65ea533531f847376` (`2026-11-18`)
- **License**: Dual-licensed MIT OR Apache-2.0 (`references/if-i-wi-fi/LICENSE`)
- **Temuan Terverifikasi dari Source Code (`VERIFIED_SOURCE_CODE`)**:
  - **Target Hardware (`docs/HARDWARE.md`, baris 11–24)**: Arduino UNO Q memiliki Qualcomm QRB2210 (4x Cortex-A53, Debian Linux ARM64) + STM32U585 (Zephyr MCU) yang berkomunikasi via `arduino-router` (MessagePack RPC pada `/var/run/arduino-router.sock`).
  - **Akuisisi RSSI Linux (`rssi/rssi_demo.py`, baris 84–155 & `rssi/decision_engine.py`, baris 86–136)**:
    - Auto-deteksi interface `wlan*`/`wlx*`/`wlp*` melalui `/sys/class/net` atau `ip link show`.
    - Membaca RSSI dari `/proc/net/wireless` (~0 ms) atau `/usr/sbin/iw dev <iface> link` (~5 ms di UNO Q).
    - Menggunakan *UDP traffic generator* ringan ke default gateway (`_traffic_generator`) agar driver WiFi aktif memperbarui nilai RSSI hingga ~20 Hz.
  - **Signal Processing & Deteksi Statistik (`docs/HOW_IT_WORKS.md`, baris 40–68 & `rssi/rssi_demo.py`, baris 14–22)**:
    - Median filter 5-sampel untuk membuang spike tunggal (6–11 dB).
    - Fitur: `swing` (5th–95th percentile trimmed peak-to-peak), `jitter` (stdev), `level` (`|RSSI - empty_median|`).
    - Histeresis: sampel *hot* jika varians melewati threshold otomatis (`1.4 * p95` rasio baseline) atau *level shift* melewati band; aktif pada >=70% hot samples dan mati di <25%.
  - **ML Classifier (`rssi/rssi_ml.py`, baris 62–149)**: `RandomForestClassifier` (9 fitur: mean, std, min, max, range, gradient mean/std/max_abs, zero-crossing rate) dengan lazy import `sklearn`. *Catatan*: RandomForest butuh data berlabel (`still` vs `move`), berbeda dengan kebutuhan unsupervised `IsolationForest` di WiGuard AI.
  - **Bridge MCU (`firmware/uno-q-bridge/uno-q-bridge.ino`, baris 32–138)**: Menggunakan `#include <Arduino_RouterBridge.h>`, `Bridge.begin()`, dan `Bridge.provide(...)`.

### 8.3 Arduino App Bricks Examples (`references/arduino-app-bricks-examples`)
- **Commit Hash**: `89dd03f82547fff0e0e0f2f965c4725587507332` (`2026-11-27`)
- **License**: MPL-2.0 (`references/arduino-app-bricks-examples/LICENSE.txt`)
- **Temuan Terverifikasi dari Source Code (`VERIFIED_SOURCE_CODE`)**:
  - **Struktur App Lab Minimum (`core-and-foundational/02-led-matrix/02-led-matrix-frame/`)**:
    - `app.yaml` (`name`, `description`, `icon`)
    - `python/main.py`: `from arduino.app_utils import App, Bridge, Frame`, mengirim array `8x13` `uint8` (skala kecerahan 0–7) via `Bridge.call("draw", frame.to_board_bytes())`, dijalankan dengan `App.run(user_loop=loop)`.
    - `sketch/sketch.ino`: `#include <Arduino_RouterBridge.h>`, `#include <Arduino_LED_Matrix.h>`, `matrix.begin()`, `matrix.setGrayscaleBits(3)`, `Bridge.begin()`, `Bridge.provide("draw", draw)`.
    - `sketch/sketch.yaml`: `platform: arduino:zephyr`.

### 8.4 Perbandingan & Atribusi Lisensi
| Referensi | Konsep yang Dapat Diadopsi | Batasan / Catatan Lisensi |
|---|---|---|
| **If-I-Wi-Fi** | Pola akuisisi `iw`/`/proc/net/wireless`, median filter 5-sampel, trimmed swing, histeresis, UDP keep-alive gateway | MIT/Apache-2.0 — wajib cantumkan atribusi jika mengadaptasi logika/kode. |
| **Arduino App Bricks** | Struktur `app.yaml`, `App.run()`, `Bridge.call`, `Frame` 8x13 LED Matrix | MPL-2.0 — jika memodifikasi/menyalin file berlisensi MPL-2.0, simpan pemberitahuan SPDX/lisensi di file tersebut. |
| **RuView** | Konsep UI *Security Observatory* & *honest intelligence* | MIT — source UI tidak ada di sparse checkout lokal. |

---

## 9. Laptop WiFi Feasibility

### 9.1 Diagnostik Adapter & Kemampuan Pengukuran (`VERIFIED_LOCAL`)
- **Adapter**: `RZ616 Wi-Fi 6E 160MHz` (MediaTek, Inc., driver `3.3.0.1030`, 5/10/2024).
- **Status Koneksi**: `connected` pada band `5 GHz` (802.11ac, Channel 149, LinkSpeed 866.7 Mbps). *(SSID/BSSID/MAC disensor demi keamanan).*
- **Hosted Network**: `No` (fitur legacy Windows Hosted Network tidak didukung driver).
- **Ketersediaan RSSI**: `netsh wlan show interfaces` pada sistem ini mengekspos **keduanya**: `Signal : 78%` dan **`Rssi : -64` (dBm langsung)**.

### 9.2 Hasil Eksperimen Sampling (15.8 Detik, Non-Destruktif)
- **Sampel terkumpul**: 25 sampel berturut-turut dengan jeda loop `500 ms`.
- **Waktu eksekusi `netsh`**: 122.3 ms – 248.4 ms (median ~134 ms); interval efektif ~630 ms (~1.58 Hz).
- **Observasi Nilai**:
  - `Signal`: berfluktuasi antara `79%` dan `80%` (kuantisasi 1%).
  - `Rssi`: konstan di `-64 dBm` pada seluruh 25 sampel (kondisi laptop diam).
- **Limitasi Terukur**:
  1. Spawning proses `netsh.exe` memiliki overhead ~134 ms per polling (batas atas ~6–7 Hz).
  2. Driver MediaTek RZ616 menerapkan *smoothing*/kuantisasi 1 dBm pada nilai `Rssi` sehingga perubahan mikro saat diam tidak terlihat pada dBm mentah.
  3. **Rekomendasi Akuisisi**: Gunakan `netsh wlan show interfaces` sebagai *baseline* cepat di Python (zero extra dependencies, sudah mengembalikan `Rssi` dBm langsung) dengan fallback evaluasi Windows Native WLAN API (`wlanapi.dll` via `ctypes`) di M2 jika dibutuhkan polling >5 Hz tanpa overhead spawn proses.

---

## 10. Arduino UNO Q Feasibility

Status keseluruhan hardware fisik: **`BLOCKED_HARDWARE_UNAVAILABLE`** (unit Arduino UNO Q belum terhubung/tersedia saat audit M1.0).

| Aspek | Status Bukti | Analisis Teknis |
|---|---|---|
| **Arsitektur Dual-Processor** | `DOCUMENTED` / `VERIFIED_SOURCE_CODE` | Linux MPU (Debian ARM64, QRB2210) menjalankan Python collector/HTTP client; MCU (STM32U585 Zephyr) mengontrol LED Matrix 8x13 via `Arduino_RouterBridge`. |
| **Akuisisi RSSI Linux** | `VERIFIED_SOURCE_CODE` (If-I-Wi-Fi) | Dapat membaca `/proc/net/wireless` atau `/usr/sbin/iw dev wlan0 link`. Perlu validasi nama interface aktual (`wlan0` vs lainnya) dan apakah container App Lab memiliki akses ke interface host (`network_mode` / privileges). |
| **Komunikasi Lokal & Offline** | `INFERRED` / `NOT_TESTED` | UNO Q terhubung ke Mobile Hotspot laptop Windows dan mengirim `POST /api/telemetry` ke IP lokal laptop (`port 8000`). Harus diuji tanpa internet agar Windows tidak memblokir traffic lokal di Firewall (Public vs Private profile). |
| **LED Matrix (8x13)** | `VERIFIED_SOURCE_CODE` (App Bricks) | Menggunakan `Arduino_LED_Matrix` + `Frame` (`8x13` uint8). Pola `OFFLINE` (X), `CALIBRATING`, `READY` (Checkmark), `ARMED_NORMAL` (Shield), `ACTIVITY_DETECTED`, `ALERT` (!) sangat layak di-render di resolusi 8x13. |
| **Edge AI di ARM64** | `INFERRED` | PRD menetapkan fallback resmi **inference di FastAPI laptop**, sementara UNO Q cukup bertindak sebagai sensor & aktuator LED Matrix. Ini jauh lebih aman untuk batas waktu 5 jam. |

---

## 11. Recommended System Architecture

Arsitektur paling sederhana yang memenuhi PRD dan prinsip *Laptop-First* adalah **monolith modular lokal** tanpa message broker:

```text
[Data Sources]
  ├── SIMULATION (Simulator adapter di backend)
  ├── LAPTOP_LIVE (Windows netsh / wlanapi poller)
  └── ARDUINO_LIVE (UNO Q Python -> HTTP POST)
          │
          ▼  (Unified Telemetry Contract)
[FastAPI Backend — Single Process]
  ├── sensing.py   (Validasi, Deduplikasi/Stale check, Rolling Buffer 120s)
  ├── detector.py  (Calibration per-source, Median Filter, Features, IsolationForest + Fallback)
  ├── security.py  (Away Mode, State Machine, Hysteresis, Cooldown)
  ├── storage.py   (SQLite data/wiguard.db — Events & Calibration metadata)
  └── main.py      (REST API + WebSocket /ws/telemetry + Telemetry response -> led_pattern)
          │
          ├──► WebSocket (/ws/telemetry) ──► [React SPA Dashboard]
          └──► HTTP Response (led_pattern) ─► [Arduino UNO Q Bridge -> LED Matrix 8x13]
```

- **Penanganan Kegagalan**: Jika tidak ada telemetri valid selama `> 5 detik`, backend otomatis memicu transisi ke `OFFLINE` dan mengirim `led_pattern: "offline"` (atau jika koneksi putus, MCU menampilkan pola `OFFLINE` setelah timeout lokal).
- **Source Switching**: Mengubah sumber data (`SIMULATION` ↔ `LAPTOP_LIVE` ↔ `ARDUINO_LIVE`) wajib mengosongkan rolling buffer aktif dan memuat/meminta kalibrasi milik sumber tersebut (tidak boleh mencampur baseline).

---

## 12. AI/ML and Signal Processing Recommendation

1. **Preprocessing**: Terapkan **5-sample Median Filter** (mengadopsi pola *If-I-Wi-Fi*) untuk meredam *driver spike* sebelum ekstraksi fitur. Catat juga metrik *stale/duplicate ratio* karena uji laptop menunjukkan nilai `-64 dBm` bisa berulang konstan.
2. **Feature Extraction (Rolling Window 5 detik)**: Fokus pada fitur yang terbukti informatif dan ringan:
   - `mean`, `std`, `variance`, `trimmed_range` (P95–P5), `mean_abs_diff`, `baseline_deviation` (`|current_median - baseline_median|`), dan `mad` (Median Absolute Deviation).
3. **Prioritas Algoritma (Evidence-Based)**:
   - **Tahap 1 (Wajib P0 — Primary Reliable Engine)**: **Robust Adaptive Statistical Threshold** (z-score / MAD terhadap baseline + *level shift* + histeresis temporal 3 detik). Terbukti bekerja langsung dengan 15–60 detik kalibrasi tanpa risiko *overfitting*.
   - **Tahap 2 (Wajib P0 — ML Layer)**: **Isolation Forest** (`scikit-learn`, `random_state=42`, `n_estimators=50–100`) dilatih pada *sliding feature windows* dari data kalibrasi normal (misal window 5s dengan stride 1s dari 60s kalibrasi = ~55 window). Jika jumlah window valid `< 20` atau varians baseline `0` (sinyal flat konstan), sistem **wajib** memakai Fallback Statistik dan melaporkan `detection_method: "statistical_fallback"` secara jujur di UI.
4. **Kalibrasi & Validasi**: Durasi default 60s (opsi quick-test 15–20s saat demo jika diperlukan konfigurasi) dengan validasi kualitas noise baseline sebelum mengizinkan *Away Mode*. Akurasi, precision, recall, dan latency **belum diukur** (`NOT_TESTED`) dan harus diuji setelah implementasi.

---

## 13. Frontend and UI/UX Recommendation

- **Visual Direction**: *Futuristic Security Observatory* bertema gelap (`#080D16` primary, `#0D1522` secondary, `#111C2B` panel, `#243247` border, monospace + `tabular-nums` untuk angka telemetri).
- **Anti-AI-Slop & Kejujuran Visual**:
  - Dilarang menampilkan *fake human pose*, koordinat ruangan palsu, radar palsu, atau probabilitas penyusup.
  - Badge status sumber data (`SIMULATION`, `LAPTOP_LIVE`, `ARDUINO_LIVE`) harus permanen dan kontras di header.
  - Status keamanan wajib memadukan **ikon + teks + warna** (tidak hanya warna).
- **Layout Minimal (Single-Page, Tanpa Router)**:
  - **Header**: Branding WiGuard AI, Badge Sumber Data, Status Koneksi Perangkat, Toggle Sumber/Simulasi.
  - **Control Bar**: Status Keamanan Saat Ini, Tombol *Start Calibration* (+ progress bar), Tombol *Arm / Disarm Away Mode*, Link Eksternal Verifikasi CCTV (placeholder berlabel).
  - **Main Grid**: Kiri = **Security Observatory** (Default: **2D Canvas/SVG RF Field Observatory** yang ringan & selalu bekerja; **P1**: opsi *3D Three.js Wireframe Room* dengan fallback otomatis jika WebGL tidak tersedia). Kanan = **Sensor Metrics** (RSSI dBm, Variance, Motion Score, Anomaly Score, Active Method).
  - **Bottom Section**: **Real-Time RSSI Chart** (Recharts dengan garis baseline & marker alert) + **Event History** & **Device Health**.

---

## 14. Proposed API and Telemetry Contract

### 14.1 Unified Telemetry Input (`POST /api/telemetry`)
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
  "radio_link_id": "ap-5ghz-ch149",
  "valid": true
}
```
- **Perbaikan dari skema kandidat**: Menambahkan `radio_link_id` (hash/label non-sensitif dari link aktif agar pergantian AP/jaringan memicu *recalibration required*), serta aturan ketat bahwa `rssi_dbm` dan `estimated_rssi_dbm` tidak boleh diisi sekaligus oleh nilai estimasi yang menyamar sebagai pengukuran langsung.

### 14.2 Telemetry Response (untuk Arduino & Collector)
```json
{
  "accepted": true,
  "security_state": "ARMED_NORMAL",
  "led_pattern": "shield",
  "calibration_valid": true
}
```

### 14.3 Endpoint Minimal REST + WebSocket
- `GET /api/health`, `GET /api/status`, `GET /api/device`
- `POST /api/telemetry`, `POST /api/source` (switch `SIMULATION | LAPTOP_LIVE | ARDUINO_LIVE`)
- `POST /api/calibration/start`, `POST /api/calibration/reset`
- `POST /api/security/arm`, `POST /api/security/disarm`
- `GET /api/events`, `POST /api/events/{id}/ack`
- `POST /api/simulation/start`, `POST /api/simulation/stop` (dengan skenario: `stable`, `noise`, `short_disturbance`, `sustained_activity`, `offline`)
- `WS /ws/telemetry` (broadcast status, metrik, sinyal, dan alert real-time).

---

## 15. Recommended Solo Developer Folder Structure

```text
hackaton HLM/
├── apps/
│   ├── backend/
│   │   ├── app/
│   │   │   ├── __init__.py
│   │   │   ├── main.py         # FastAPI app, REST routes, WebSocket hub
│   │   │   ├── config.py       # Settings & thresholds
│   │   │   ├── schemas.py      # Pydantic contracts (3 data sources)
│   │   │   ├── sensing.py      # Validation, rolling buffer, laptop live poller
│   │   │   ├── detector.py     # Calibration, features, Isolation Forest + fallback
│   │   │   ├── security.py     # Away Mode & state machine + cooldown
│   │   │   ├── storage.py      # SQLite (sqlite3) event persistence
│   │   │   └── simulator.py    # Explicit synthetic telemetry generator
│   │   ├── tests/              # Pytest unit & API integration tests
│   │   ├── pyproject.toml
│   │   └── uv.lock
│   └── frontend/
│       ├── src/
│       │   ├── components/     # Header, SecurityStatus, Observatory (2D/3D), SignalChart, Metrics, DeviceStatus, EventHistory
│       │   ├── hooks/          # useTelemetry.ts (WebSocket + reconnect)
│       │   ├── lib/            # api.ts, types.ts
│       │   ├── App.tsx
│       │   ├── main.tsx
│       │   └── index.css
│       └── package.json
├── device/
│   └── uno-q/
│       ├── app.yaml            # App Lab metadata
│       ├── python/main.py      # Linux RSSI reader (iw/proc) + HTTP client + Bridge caller
│       └── sketch/
│           ├── sketch.ino      # Arduino_RouterBridge + 8x13 Arduino_LED_Matrix
│           └── sketch.yaml     # platform: arduino:zephyr
├── data/                       # wiguard.db (gitignored)
├── docs/mvp/prd.md
├── docs/output/M1_0_PROJECT_DISCOVERY_REPORT.md
└── scripts/                    # dev.ps1, test.ps1 (opsional untuk 1-command run)
```
*Justifikasi*: Setiap file memiliki satu tanggung jawab jelas tanpa repository pattern atau layer abstraksi berlebih.

---

## 16. Testing and Validation Readiness

- **Siap Diuji Sekarang (Software & Laptop)**:
  - Unit & Integration tests backend (`pytest` + `httpx` TestClient + `pytest-asyncio`): validasi telemetri, pemisahan sumber data, kalibrasi, Isolation Forest & fallback statistik, state machine, SQLite, REST & WebSocket.
  - Component & E2E tests frontend (`vitest` + `@testing-library/react` + `@playwright/test`).
  - Integrasi `LAPTOP_LIVE` dengan `netsh` pada koneksi WiFi lokal.
- **Urutan Validasi Bertahap**:
  1. `SIMULATION` → Telemetry → Calibration → Detection → Away Mode → Alert → SQLite → WebSocket → Dashboard.
  2. `LAPTOP_LIVE` → Real `netsh` RSSI → Telemetry → Calibration → Detection Evaluation → Dashboard.
  3. `ARDUINO_LIVE` *(menunggu hardware)* → Real UNO Q `iw`/`/proc` RSSI → Telemetry → Calibration → Detection → Alert → Dashboard → LED Matrix 8x13.
- *Catatan*: Keberhasilan simulasi maupun akuisisi sinyal laptop **tidak** menggantikan validasi deteksi aktivitas manusia maupun validasi hardware Arduino UNO Q.

---

## 17. Security and Privacy Considerations

- **Jaringan Lokal**: Bind FastAPI pada `0.0.0.0:8000` hanya di jaringan lokal/hotspot terpercaya saat demo; jangan ekspos ke internet publik. Batasi CORS ke origin frontend lokal (`localhost:5173`).
- **Validasi & Integritas**: Validasi tipe, rentang RSSI (`-120` s/d `0 dBm`), dan daftar `device_id` yang diizinkan via Pydantic; dukung optional `X-Device-Token` header sederhana.
- **SQLite Safety**: Gunakan *parameterized SQL queries* secara ketat untuk mencegah SQL injection.
- **Privasi & Redaksi**: Jangan menyimpan atau menampilkan SSID/BSSID/MAC asli di log publik atau event database jika tidak diperlukan (gunakan `radio_link_id` ter-hash atau label generik).
- **Disclaimer Produk**: UI dan dokumentasi wajib menegaskan bahwa WiGuard AI adalah prototipe hackathon pendamping CCTV, bukan sistem alarm tersertifikasi.

---

## 18. Risk Register

| Risk ID | Description | Probability | Impact | Mitigation | Status | Required Validation |
|---|---|---|---|---|---|---|
| R-01 | Hardware Arduino UNO Q terlambat/belum tersedia | High | High | Terapkan arsitektur 3-source (`SIMULATION`, `LAPTOP_LIVE`, `ARDUINO_LIVE`) | Active | Uji hardware fisik saat unit tiba |
| R-02 | Driver smoothing / kuantisasi RSSI laptop (`-64 dBm` konstan) | High | Medium | Gunakan deteksi *stale reading*, fallback statistik, & uji gerak nyata di M2/M7 | Verified Local | Eksperimen gerak terkontrol |
| R-03 | Waktu development melebihi ~5 jam | Medium | High | Fokus 100% pada P0 dulu; 2D Observatory sebagai default sebelum 3D | Active | Tracking milestone ketat |
| R-04 | Container App Lab UNO Q memblokir akses interface WiFi host | Medium | High | Uji `iw`/`/proc/net/wireless` di awal M6; siapkan fallback script Python langsung di Debian host | Pending HW | Hardware Gate H02 |
| R-05 | Firewall Windows memblokir koneksi HTTP dari UNO Q ke port 8000 | Medium | High | Pastikan profil jaringan hotspot di Windows & aturan port lokal saat integrasi | Pending HW | Hardware Gate H05 |
| R-06 | Tercampurnya data/kalibrasi Simulation dan Live | Low | High | Isolasi kalibrasi per `(source, device_id, radio_link_id)` & label UI permanen | Planned | Automated integration test |
| R-07 | False positive akibat noise RF / interferensi | Medium | Medium | 5-sample median filter, temporal persistence (3s), & alert cooldown (15s) | Planned | Uji lingkungan diam vs gerak |

---

## 19. Hackathon Feasibility Assessment

| Feature / Area | Classification | Rationale |
|---|---|---|
| Backend Core (Ingestion, Buffer, Calibration, State Machine, SQLite, WS) | `FEASIBLE` | Paket Python lengkap terinstal; arsitektur sederhana. |
| Statistical Adaptive Fallback + Isolation Forest | `FEASIBLE` | `scikit-learn` & `scipy` terinstal; fallback menjamin ketahanan jika data minim. |
| Explicit Simulation Mode (`SIMULATION`) | `FEASIBLE` | Kritis untuk dev & demo fallback; cepat dibuat. |
| Laptop Live Acquisition (`LAPTOP_LIVE`) | `CONDITIONALLY_FEASIBLE` | Terbukti bisa membaca RSSI dBm (`netsh`), namun dibatasi ~1.5–6 Hz & driver smoothing. |
| Frontend P0 Dashboard (Controls, Metrics, Recharts, Events) | `FEASIBLE` | React + Tailwind + Recharts siap; hindari overengineering. |
| 3D Security Observatory (Three.js / R3F) | `CONDITIONALLY_FEASIBLE` | Library terinstal, namun berisiko memakan waktu; buat 2D Observatory dulu sebagai P0-safe fallback. |
| Arduino UNO Q Integration (`ARDUINO_LIVE` + LED Matrix) | `BLOCKED` (saat ini) / `CONDITIONALLY_FEASIBLE` | Pola kode terverifikasi di referensi, tetapi eksekusi tertahan ketersediaan board fisik. |

- **Minimum Viable Demo**: Dashboard berfungsi end-to-end dengan data nyata (`ARDUINO_LIVE` jika board tersedia, atau `LAPTOP_LIVE` + penjelasan arsitektur UNO Q, dengan `SIMULATION` hanya sebagai demonstrasi skenario terkontrol yang berlabel jelas).

---

## 20. Recommended Decisions

- **Verified Technical Decisions**:
  - Gunakan arsitektur monorepo tunggal (FastAPI + SQLite `sqlite3` + React SPA).
  - Gunakan 5-sample median filter + Statistical Adaptive Threshold sebagai fondasi deteksi utama, dilengkapi Isolation Forest saat sample windows memadai.
  - Gunakan pola `Arduino_RouterBridge` + `Arduino_LED_Matrix` (8x13) dari `arduino-app-bricks-examples` untuk UNO Q.
- **Recommended Decisions**:
  - Bangun **2D RF Field Observatory** terlebih dahulu agar dashboard fungsional cepat selesai, baru tambahkan **3D Wireframe Room** (R3F) jika waktu tersisa.
  - Gunakan `netsh wlan show interfaces` sebagai adapter `LAPTOP_LIVE` awal (zero-dependency, langsung memberi `Rssi` dBm).
- **Decisions Requiring Product-Owner Approval**:
  - Menyetujui penggabungan klarifikasi **3-source telemetry (`SIMULATION`, `LAPTOP_LIVE`, `ARDUINO_LIVE`)** ke dalam rencana implementasi (M1.1) dan pembaruan PRD.
  - Menyetujui penyesuaian target durasi kalibrasi opsional (mis. 60s default, 15–20s quick-demo mode) jika dibutuhkan saat demo panggung.
- **Decisions Requiring Hardware Validation**:
  - Konfirmasi nama interface WiFi di UNO Q, akses `iw` di dalam App Lab container, dan konektivitas HTTP lokal UNO Q → Laptop Hotspot.

---

## 21. Proposed Next Milestone

**M1.1 — Architecture & Implementation Plan (Tanpa Eksekusi Kode Produk)**
- Menyelaraskan PRD dengan klarifikasi *Laptop-First* (kontrak 3 sumber data, isolasi kalibrasi, skema API final).
- Menyusun rencana implementasi bertahap berbasis vertical slice (M2 Sensing & Calibration → M3 AI & Security Engine → M4 Backend API/WS/SQLite → M5 Frontend Dashboard → M6 Arduino UNO Q Integration → M7 Testing).
- Tidak memulai penulisan kode fitur sebelum M1.1 disetujui oleh Product Owner.

---

## 22. Final Readiness Assessment

| Dimension | Readiness | Notes |
|---|---|---|
| Product Readiness | `DOCUMENTED` | PRD lengkap, butuh penyelarasan klausul *Laptop-First*. |
| Repository Readiness | `VERIFIED_LOCAL` | Struktur siap, kode produk belum dibuat. |
| Backend Environment | `VERIFIED_LOCAL` | Python 3.12 + seluruh 47 paket siap di `.venv`. |
| Frontend Environment | `VERIFIED_LOCAL` | Node 24 + seluruh paket React/Vite/Three/Recharts siap. |
| Laptop WiFi Readiness | `VERIFIED_LOCAL` | `RZ616 Wi-Fi 6E` terhubung & mengekspos RSSI dBm via `netsh`. |
| Arduino Hardware Readiness | `BLOCKED` | `BLOCKED_HARDWARE_UNAVAILABLE` — board fisik belum tersedia. |
| Software Implementation | `NOT_STARTED` | Sesuai batasan fase M1.0. |
| Offline Readiness | `VERIFIED_LOCAL` | Semua dependensi backend & frontend tersedia lokal. |

**Overall Status**: **`M1_0_READY_FOR_IMPLEMENTATION_PLANNING`**

---

## 23. Evidence and Reference Index

### Inspected Files
- `docs/mvp/prd.md` (lines 1–2519)
- `README.md`, `.gitignore`, `.mcp.json`
- `apps/backend/pyproject.toml`, `apps/frontend/package.json`, `apps/frontend/src/App.tsx`, `apps/frontend/vite.config.ts`
- `.agents/skills/{fastapi,tdd,antislop,ponytail}/SKILL.md`

### Reference Repository Commits & Source Citations
- `references/ruview` — Commit `20fba4d97bb718f3f5a8e165ad810442d481443e` (`README.md`, `LICENSE` [MIT]; sparse checkout tanpa folder `ui/`/`src/`).
- `references/if-i-wi-fi` — Commit `a6c2c5f1d6f33db9346dede65ea533531f847376` (`README.md`, `LICENSE` [MIT/Apache-2.0], `docs/HARDWARE.md`, `docs/HOW_IT_WORKS.md`, `rssi/rssi_demo.py`, `rssi/decision_engine.py`, `rssi/rssi_ml.py`, `rssi/rssi_capture.py`, `firmware/uno-q-bridge/uno-q-bridge.ino`).
- `references/arduino-app-bricks-examples` — Commit `89dd03f82547fff0e0e0f2f965c4725587507332` (`LICENSE.txt` [MPL-2.0], `core-and-foundational/02-led-matrix/02-led-matrix-frame/{app.yaml,python/main.py,sketch/sketch.ino,sketch/sketch.yaml}`, `core-and-foundational/03-bridge-basics/01-call-sketch-function-from-python/{python/main.py,sketch/sketch.ino}`).

### Executed Diagnostic Commands & Results
- `git --version` (`2.56.1.windows.1`), `node --version` (`v24.21.0`), `npm --version` (`11.9.0`), `python --version` (`3.12.0`), `uv --version` (not found).
- `npm --prefix apps/frontend list --depth=0` → Exit 0, seluruh paket frontend terinstal.
- `apps/backend/.venv/Scripts/python.exe -c "import importlib.metadata ..."` → Exit 0, 47 paket terinstal.
- `netsh wlan show interfaces`, `netsh wlan show drivers`, `Get-NetAdapter -Physical` → Adapter `RZ616 Wi-Fi 6E 160MHz` (`Up`, `866.7 Mbps`, `Signal: 78%`, `Rssi: -64`).
- Uji sampling `netsh` 25 iterasi (~15.8s) → `cmd=122.3–248.4ms`, `sig=79%–80%`, `rssi=-64 dBm`.

### Unverified Assumptions
- Kemampuan aktual akses interface WiFi di dalam container Arduino App Lab pada board UNO Q.
- Sensitivitas variasi RSSI terhadap pergerakan manusia nyata pada laptop `RZ616` maupun UNO Q (belum dilakukan eksperimen gerak berlabel).
