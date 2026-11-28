# WiGuard AI — M6.1 Real Human Presence & Motion Experiment Report

> **Project**: WiGuard AI — *Beyond the Camera. Beyond the Blind Spot.*  
> **Phase**: M6.1 — Real Human Presence & Motion Experiment (Laptop-Only)  
> **Date**: 2026-11-28  
> **Validation Status**: `MANUAL_EXPERIMENT_PENDING` (Baseline Teknis Saat Ini: `WIFI_SIGNAL_ACQUISITION_VALIDATED_ONLY`)

---

## 1. Executive Summary

Validasi pipeline langsung (*end-to-end live pipeline*) pada laptop Windows menggunakan adapter **MediaTek RZ616 Wi-Fi 6E 160MHz** telah diverifikasi berjalan penuh tanpa error: telemetri nyata `LAPTOP_LIVE` mengalir dari `netsh wlan show interfaces` → `FastAPI` → `WebSocket /ws/telemetry` → `React Dashboard` (`http://127.0.0.1:5174`).

Namun, **pengujian fisik kehadiran dan pergerakan manusia terkontrol (`T01–T06`) belum dapat diselesaikan secara otomatis** karena membutuhkan partisipasi fisik Product Owner/observer nyata untuk mengosongkan ruangan (`EMPTY_ROOM`), berdiam diri (`ONE_PERSON_STILL` / `MULTIPLE_PEOPLE_STILL`), dan bergerak (`ONE_PERSON_MOVING` / `MULTIPLE_PEOPLE_MOVING`). Oleh karena itu, status validasi ditetapkan sebagai **`MANUAL_EXPERIMENT_PENDING`**.

---

## 2. Current Application Status

| Komponen | URL / Endpoint | Status Terverifikasi |
|---|---|---|
| **Backend FastAPI** | `http://127.0.0.1:8000/api/health` | `ok` (`active_source: "LAPTOP_LIVE"`, `db_ok: true`) |
| **API Status** | `http://127.0.0.1:8000/api/status` | Aktif melayani snapshot real-time |
| **WebSocket** | `ws://127.0.0.1:8000/ws/telemetry` | Aktif mengirim frame `LAPTOP_LIVE` (`history: 120` titik) |
| **Frontend Dashboard** | `http://127.0.0.1:5174/` | HTTP `200`, badge `LAPTOP LIVE`, `0` console errors |

---

## 3. WiFi Adapter Information

Hasil inspeksi langsung `netsh wlan show interfaces` saat eksperimen:
- **Interface**: `Wi-Fi` (`RZ616 Wi-Fi 6E 160MHz`, MediaTek)
- **State**: `connected`
- **Band / Channel**: `5 GHz`, Channel `149`
- **Link Rate**: `866.7 Mbps` (Receive & Transmit)
- **Signal Quality**: `79%`
- **Direct RSSI**: `-63 dBm` *(identitas SSID/BSSID/MAC disensor sesuai aturan privasi)*

---

## 4. Live Telemetry Measurements

Observasi langsung dari `/api/status` dan `/ws/telemetry` dalam kondisi stasioner saat ini:
- **Active Source**: `LAPTOP_LIVE` (`direct_rssi`)
- **Effective Sampling Rate**: `2.37 – 2.48 Hz`
- **Valid Samples**: `848` (meningkat ke `866` pada frame WS berikutnya)
- **Failed Polls**: `0`
- **Repeated Identical Values**: `847 / 848` (`99.88%` identik pada kondisi diam)
- **Statistik Sinyal Saat Ini**: `current_rssi = -63.0 dBm`, `mean = -63.0 dBm`, `std = 0.0`, `variance = 0.0`, `range = 0.0`

---

## 5. Calibration Results

- **Status Kalibrasi Live Saat Ini**: `idle` (`detection_method: "unavailable"`, `model_ready: false`) — belum dilakukan kalibrasi ruangan kosong karena ruangan belum dipastikan kosong (`EMPTY_ROOM`) oleh Product Owner.
- **Kesiapan Workflow**: Alur kalibrasi penuh (`60–120 detik`, minimal `100` sampel valid) dan opsi `Quick (15s)` siap dijalankan langsung dari dashboard begitu Product Owner memulai skenario `T01`.

---

## 6. Actual Experiment Scenarios and Ground Truth

| Scenario | Ground Truth | Duration | Status Saat Ini |
|---|---|---|---|
| **T01** | `EMPTY_ROOM` | 60 s | `NOT_TESTED` (Menunggu eksekusi fisik Product Owner) |
| **T02** | `ONE_PERSON_STILL` | 30 s | `NOT_TESTED` (Menunggu eksekusi fisik Product Owner) |
| **T03** | `ONE_PERSON_MOVING` | 30 s | `NOT_TESTED` (Menunggu eksekusi fisik Product Owner) |
| **T04** | `MULTIPLE_PEOPLE_STILL` | 30 s | `NOT_TESTED` (Menunggu eksekusi fisik Product Owner) |
| **T05** | `MULTIPLE_PEOPLE_MOVING` | 30 s | `NOT_TESTED` (Menunggu eksekusi fisik Product Owner) |
| **T06** | `EMPTY_ROOM_RECOVERY` | 60 s | `NOT_TESTED` (Menunggu eksekusi fisik Product Owner) |

*Catatan kejujuran*: Tidak ada label `EMPTY_ROOM` atau `HUMAN_MOVEMENT` yang dibuat secara sintetis maupun disimpulkan dari fluktuasi sinyal tanpa observer nyata.

---

## 7. Signal Statistics per Scenario

Hanya data kondisi stasioner pra-eksperimen yang terukur saat ini:
- **Pre-Experiment Stationary Observation**: `n = 848` sampel, `RSSI = -63.0 dBm` konstan (`min = -63.0`, `max = -63.0`, `std = 0.0`, `Signal Quality = 79%`).
- **T01–T06**: `NOT_TESTED` — statistik per skenario akan terisi otomatis dalam file CSV di `data/raw/` setelah Product Owner menjalankan sesi **Human Motion Experiment** di dashboard.

---

## 8. Motion Detection Results

- **Status**: `NOT_TESTED` pada pergerakan manusia nyata (`HUMAN_MOTION_VALIDATION_PENDING`).
- Pada kondisi diam pra-eksperimen, tidak ada anomali palsu yang dipicu (`motion_score = 0.0`, `anomaly_score = 0.0`).

---

## 9. Human Presence Detection Results

- **Status**: `NOT_TESTED` (`MANUAL_EXPERIMENT_PENDING`).
- Klasifikasi ruangan kosong vs terisi (termasuk orang diam `T02`/`T04`) tidak dapat diklaim tanpa data perbandingan `T01` (*empty room*) yang sebenarnya.

---

## 10. Backend and Frontend Synchronization

Verifikasi silang antara `http://127.0.0.1:8000/api/status`, `ws://127.0.0.1:8000/ws/telemetry`, dan browser headless Chromium pada `http://127.0.0.1:5174/` menunjukkan:
- Badge sumber menampilkan **`LAPTOP LIVE`** secara akurat.
- Status koneksi menampilkan **`Sensor Connected`**.
- Nilai RSSI **`-63 dBm`** tampil sinkron di UI.
- **`0` console errors** di browser.

---

## 11. Detection Limitations

1. **Kuantisasi & Driver Smoothing**: Adapter `RZ616` melalui `netsh` membulatkan RSSI ke bilangan bulat 1 dBm dan melakukan smoothing (`-63 dBm` konstan saat diam).
2. **Single-Link RSSI**: Satu pasang AP–Laptop hanya mengukur kekuatan sinyal agregat (bukan *Channel State Information* / CSI multi-subcarrier), sehingga **tidak** dapat menghitung jumlah orang (`T04` vs `T02`) maupun melokalisasi posisi secara presisi.
3. **Sensitivitas Orang Diam**: Orang yang diam di luar jalur langsung (*Fresnel zone*) antara laptop dan router berpotensi tidak menghasilkan perubahan RSSI yang terukur.

---

## 12. Root Cause Analysis (Flat Signal in Stationary State)

Pembacaan `-63 dBm` yang konstan (`847/848` pengulangan) saat observasi stasioner disebabkan oleh kombinasi:
1. **Driver Smoothing**: Driver MediaTek RZ616 merata-ratakan RSSI secara internal sebelum mengeksposnya ke Windows WLAN interface.
2. **Integer Quantization (1 dBm)**: Perubahan RF sub-dB tidak terlihat pada resolusi integer dBm.
3. **Polling Overhead**: `netsh.exe` memiliki latensi eksekusi ~122–248 ms (~2.4 Hz efektif) dan tidak memicu traffic probe aktif seperti *UDP gateway keep-alive*.

---

## 13. Recommended Technical Improvements (Untuk Evaluasi Setelah Uji Fisik)

1. **Lakukan Uji Fisik T01–T06 Terlebih Dahulu**: Pastikan apakah gerakan berjalan melintasi garis pandang AP–Laptop sudah cukup mengubah `Rssi` (`-63 dBm` → misal `-67 dBm` atau fluktuasi `±2–5 dBm`).
2. **Evaluasi Windows Native WLAN API (`wlanapi.dll` via `ctypes`)**: Hanya jika setelah uji gerak `netsh` terbukti terlalu lambat (`~2.4 Hz`) untuk menangkap transien gerakan cepat. *(Catatan: Native WLAN API tetap bergantung pada driver yang sama sehingga tidak menjamin resolusi lebih tinggi dari 1 dBm).*
3. **Bandingkan dengan Arduino UNO Q (M7)**: Linux `iw dev wlan0 link` + *UDP traffic generator* ringan (pola `If-I-Wi-Fi`) berpotensi memberi refresh rate RSSI lebih tinggi (~10–20 Hz) tanpa overhead spawn proses `netsh`.

---

## 14. Final Readiness Status

- **Validation Status**: **`MANUAL_EXPERIMENT_PENDING`** (Teknis saat ini: **`WIFI_SIGNAL_ACQUISITION_VALIDATED_ONLY`**).
- **Langkah Eksekusi Product Owner di Dashboard (`http://127.0.0.1:5174/`)**:
  1. Pastikan badge **`LAPTOP LIVE`** dan **`Sensor Connected`** aktif.
  2. Klik **Start Experiment** pada panel *Human Motion Experiment*.
  3. **T01 (`EMPTY_ROOM`, 60s)**: Kosongkan area, klik **Mark Still / Baseline**, lalu klik **Calibrate (60s)** hingga status **`READY TO ARM`**, lalu klik **Activate Away Mode**.
  4. **T02 (`ONE_PERSON_STILL`, 30s)** & **T03 (`ONE_PERSON_MOVING`, 30s)**: Ubah label ke **Mark Still / Baseline** saat diam, lalu **Mark Human Movement** saat berjalan di antara laptop dan router WiFi.
  5. **T06 (`EMPTY_ROOM_RECOVERY`, 60s)**: Kosongkan area kembali dengan label **Mark Still / Baseline**, lalu klik **Stop & Save CSV** / **Export CSV** untuk analisis metrik presisi/recall.
