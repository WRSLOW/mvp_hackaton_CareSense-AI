
# PRODUCT REQUIREMENTS DOCUMENT (PRD)

# WiGuard AI

## AI-Powered WiFi Sensing for Home Security

> Beyond the Camera. Beyond the Blind Spot.

---

## 1. Document Information

| Attribute            | Description                           |
| -------------------- | ------------------------------------- |
| Product Name         | WiGuard AI                            |
| Version              | 1.0.0                                 |
| Document Type        | Product Requirements Document         |
| Product Stage        | Hackathon MVP                         |
| Development Model    | Solo Developer                        |
| Development Duration | 5 Hours                               |
| Primary Hardware     | Arduino UNO Q                         |
| Supporting Hardware  | Laptop                                |
| Development Approach | AI-Assisted Development / Vibe Coding |
| Primary Technology   | WiFi Sensing, RSSI, Machine Learning  |
| Product Category     | Smart Home Security                   |
| Target Market        | Residential Home Security             |
| Status               | Proposed MVP                          |

---

## 2. Executive Summary

WiGuard AI merupakan sistem keamanan rumah berbasis Artificial
Intelligence (AI) dan WiFi Sensing yang dirancang sebagai lapisan
keamanan tambahan untuk mendukung penggunaan CCTV konvensional.

CCTV memiliki keterbatasan karena bergantung pada jangkauan visual
kamera. Objek yang berada di luar jangkauan kamera, terhalang benda,
atau berada pada area yang tidak terlihat berpotensi tidak terpantau.

WiGuard AI memanfaatkan perubahan karakteristik sinyal WiFi untuk
mendeteksi indikasi aktivitas atau pergerakan pada lingkungan yang
dipantau tanpa menggunakan kamera tambahan maupun perangkat wearable.

Sistem menggunakan Arduino UNO Q sebagai perangkat akuisisi sinyal
WiFi dan indikator keamanan fisik, serta machine learning untuk
menganalisis perubahan pola sinyal.

Informasi ditampilkan melalui dashboard keamanan interaktif dengan
visualisasi 3D, grafik sinyal real-time, status perangkat, dan
peringatan aktivitas mencurigakan.

Pada tahap MVP, WiGuard AI berfokus pada keamanan rumah yang
ditinggalkan dalam keadaan kosong, terutama ketika pemilik rumah
sedang mudik, berlibur, atau melakukan perjalanan dinas.

WiGuard AI tidak menggantikan CCTV, tetapi memberikan informasi
tambahan yang dapat digunakan untuk mendukung proses pemantauan
dan verifikasi keamanan.

---

## 3. Background

### 3.1 Problem Statement

Sistem keamanan rumah berbasis CCTV menghadapi beberapa keterbatasan:

1. Kamera memiliki area yang tidak dapat dijangkau atau blind spot.
2. Objek dapat berada di balik penghalang visual.
3. Kamera bergantung pada kemampuan pengambilan gambar.
4. Penambahan kamera meningkatkan biaya instalasi.
5. Pemilik rumah tidak selalu dapat memantau rekaman CCTV.
6. Sebagian pengguna memiliki kekhawatiran terhadap privasi kamera.
7. Sistem keamanan tambahan sering membutuhkan sensor khusus.

Kondisi tersebut menciptakan kebutuhan terhadap teknologi keamanan
tambahan yang dapat memberikan indikasi aktivitas tanpa bergantung
sepenuhnya pada pengamatan visual.

### 3.2 Indonesia Context

Mudik merupakan salah satu aktivitas masyarakat Indonesia yang
menyebabkan banyak rumah ditinggalkan dalam periode tertentu.

Pemilik rumah membutuhkan sistem keamanan yang:

- Mudah digunakan.
- Terjangkau.
- Dapat memantau aktivitas secara otomatis.
- Memberikan peringatan ketika terjadi anomali.
- Mendukung perangkat keamanan yang telah tersedia.
- Tidak membutuhkan banyak perangkat tambahan.

WiGuard AI dikembangkan untuk menjawab kebutuhan tersebut melalui
pemanfaatan sinyal WiFi sebagai sumber informasi lingkungan.

### 3.3 Proposed Solution

WiGuard AI memanfaatkan perubahan kekuatan sinyal WiFi atau RSSI
(Received Signal Strength Indicator) untuk mendeteksi indikasi
aktivitas pada area pemantauan.

Machine learning dan statistical signal processing digunakan untuk
membedakan karakteristik lingkungan normal dengan perubahan sinyal
yang menyimpang dari baseline.

Hasil analisis digunakan untuk menghasilkan security alert yang dapat
ditindaklanjuti melalui pemeriksaan CCTV oleh pemilik rumah.

---

## 4. Product Vision

Menjadi platform wireless sensing berbasis AI yang terjangkau,
privacy-friendly, dan dapat dikembangkan untuk berbagai kebutuhan
keamanan, keselamatan, serta pemantauan lingkungan.

### 4.1 Product Mission

1. Mengembangkan sistem keamanan tambahan tanpa kamera tambahan.
2. Memanfaatkan infrastruktur WiFi yang telah tersedia.
3. Mengurangi ketergantungan terhadap jangkauan visual CCTV.
4. Memberikan indikasi aktivitas secara real-time.
5. Mengembangkan fondasi teknologi WiFi Sensing yang dapat diperluas
   untuk berbagai kebutuhan masyarakat.

### 4.2 Product Value Proposition

WiGuard AI memberikan lapisan keamanan tambahan dengan memanfaatkan
perubahan sinyal WiFi untuk mendeteksi indikasi aktivitas tanpa
bergantung sepenuhnya pada kamera.

### 4.3 Unique Selling Proposition

- Camera-independent activity sensing.
- Privacy-friendly monitoring.
- Existing WiFi infrastructure.
- Arduino-based security device.
- AI-powered anomaly detection.
- Real-time security visualization.
- Low additional hardware requirements.
- Local-first processing.

---

## 5. Target Users

### 5.1 Primary Users

Pemilik rumah yang:

- Sering meninggalkan rumah untuk mudik.
- Melakukan perjalanan dinas.
- Memiliki CCTV dengan keterbatasan jangkauan.
- Membutuhkan sistem keamanan tambahan.
- Menginginkan pemantauan tanpa kamera tambahan.

### 5.2 Secondary Users

- Pemilik toko.
- Pemilik gudang.
- Pengelola rumah kontrakan.
- Pengelola kantor kecil.
- Pengelola fasilitas publik.
- Pengembang smart home.

### 5.3 User Persona

| Attribute           | Description                                     |
| ------------------- | ----------------------------------------------- |
| Persona             | Pemilik Rumah                                   |
| Scenario            | Meninggalkan rumah selama mudik                 |
| Main Concern        | Aktivitas mencurigakan yang tidak terlihat CCTV |
| Existing Technology | WiFi dan CCTV                                   |
| Requirement         | Sistem keamanan tambahan yang mudah digunakan   |
| Expected Outcome    | Mendapatkan peringatan untuk memeriksa CCTV     |

### 5.4 Jobs To Be Done

Ketika saya meninggalkan rumah untuk mudik, saya ingin mendapatkan
peringatan apabila terdapat indikasi aktivitas yang tidak wajar,
sehingga saya dapat memeriksa kondisi rumah melalui CCTV dan
mengambil tindakan yang diperlukan.

---

## 6. MVP Goals

### 6.1 Primary Goals

MVP harus mampu membuktikan alur berikut:

1. Arduino UNO Q dapat terhubung dengan WiFi laptop.
2. Arduino UNO Q dapat membaca data RSSI nyata.
3. Sistem dapat mengirimkan data RSSI secara berkelanjutan.
4. Sistem dapat melakukan kalibrasi lingkungan normal.
5. Sistem dapat menganalisis perubahan karakteristik sinyal.
6. Sistem dapat menghasilkan indikasi aktivitas mencurigakan.
7. Dashboard dapat menampilkan data sensor secara real-time.
8. Sistem dapat menghasilkan peringatan keamanan.
9. Arduino UNO Q dapat menampilkan indikator keamanan pada LED Matrix.
10. Sistem dapat menyimpan riwayat kejadian.

### 6.2 Secondary Goals

- Menampilkan visualisasi 3D yang menarik bagi pengguna dan juri.
- Membuktikan konsep keamanan tanpa kamera tambahan.
- Menunjukkan potensi integrasi dengan CCTV.
- Menunjukkan potensi pengembangan teknologi untuk use case lainnya.

### 6.3 MVP Definition

MVP dinyatakan berhasil apabila terdapat alur end-to-end dari
pembacaan sinyal WiFi asli menggunakan Arduino UNO Q, pemrosesan
sinyal, analisis aktivitas, keputusan keamanan, dashboard real-time,
hingga indikator LED Matrix.

Keberhasilan deteksi harus didukung oleh pengujian nyata dan tidak
hanya berdasarkan data simulasi.

---

## 7. MVP Scope

### 7.1 In Scope

| ID  | Feature                       | Priority |
| --- | ----------------------------- | -------- |
| F01 | Arduino UNO Q Connectivity    | P0       |
| F02 | Real-time RSSI Acquisition    | P0       |
| F03 | Signal Monitoring             | P0       |
| F04 | Environment Calibration       | P0       |
| F05 | Motion Indicator              | P0       |
| F06 | AI Anomaly Detection          | P0       |
| F07 | Away Mode                     | P0       |
| F08 | Security Decision Engine      | P0       |
| F09 | Real-time Security Dashboard  | P0       |
| F10 | Security Alert                | P0       |
| F11 | LED Matrix Indicator          | P0       |
| F12 | Event History                 | P0       |
| F13 | Device Health Monitoring      | P0       |
| F17 | Explicit Simulation Mode      | P0       |
| F18 | Laptop Live WiFi Acquisition  | P0       |
| F14 | 3D Security Observatory       | P1       |
| F15 | CCTV Shortcut / External Link | P1       |
| F16 | CSV Event Export              | P2       |

Priority definition:

- P0: Core functionality that must be implemented.
- P1: Implemented after the core system works.
- P2: Future development.

### 7.2 Out of Scope

Fitur berikut tidak termasuk MVP hackathon:

- Human pose estimation menggunakan sinyal WiFi.
- Pelacakan posisi manusia secara presisi.
- Deteksi jumlah manusia secara akurat.
- Identifikasi wajah.
- Identifikasi identitas manusia.
- Klasifikasi pencuri dan penghuni.
- Deteksi orang yang diam secara andal.
- Deteksi detak jantung.
- Deteksi pernapasan.
- Fall detection.
- Full-body reconstruction.
- Multi-room localization.
- Advanced CSI processing.
- Multi-device wireless triangulation.
- Mobile application.
- Cloud infrastructure.
- User registration and authentication.
- WhatsApp notification.
- Full CCTV RTSP/ONVIF integration.
- Subscription and payment system.

Fitur tersebut dapat dikembangkan setelah MVP berhasil divalidasi.

---

## 8. Product Principles

### 8.1 Functionality First

Fungsi sensing dan security alert harus diprioritaskan dibandingkan
animasi, efek visual, atau kompleksitas desain.

### 8.2 Hardware First

Kemampuan Arduino UNO Q dalam membaca RSSI nyata harus diverifikasi
secepat mungkin setelah perangkat tersedia.

Apabila hardware belum tersedia saat development, gunakan adapter
simulasi yang terpisah untuk mengembangkan dan menguji software.

### 8.3 Real Data First

Seluruh informasi pada Live Mode harus berasal dari perangkat nyata.

Data sintetis hanya diperbolehkan pada Simulation Mode dan harus
diberi label yang jelas.

### 8.4 Simple Architecture

Gunakan arsitektur yang mudah dipahami dan dikembangkan oleh satu
developer dalam waktu terbatas.

Hindari:

- Microservices.
- Kubernetes.
- Message broker.
- Enterprise dependency injection.
- Repository pattern yang tidak diperlukan.
- Abstraksi berlapis tanpa kebutuhan nyata.
- Terlalu banyak file konfigurasi.
- Framework tambahan yang tidak memberikan manfaat langsung.

### 8.5 Privacy by Design

Sistem tidak membutuhkan kamera tambahan, identitas biometrik,
maupun data visual penghuni.

Pemantauan hanya dilakukan pada area yang diizinkan oleh pemilik.

### 8.6 Honest Intelligence

Sistem harus menyampaikan hasil analisis sesuai kemampuan hardware
dan model machine learning.

Sistem tidak boleh menyimpulkan bahwa seseorang merupakan penyusup
hanya berdasarkan perubahan RSSI.

---

## 9. Hardware Requirements

### 9.1 Available Hardware

| Hardware      | Quantity | Function                             |
| ------------- | -------: | ------------------------------------ |
| Arduino UNO Q |        1 | Wireless sensing device              |
| Laptop        |        1 | WiFi hotspot, development, dashboard |
| USB Cable     |        1 | Power dan koneksi jika diperlukan    |

Tidak ada kebutuhan sensor tambahan untuk target awal MVP.

### 9.2 Arduino UNO Q Responsibilities

Arduino UNO Q bertanggung jawab untuk:

- Terhubung dengan WiFi hotspot laptop.
- Membaca informasi RSSI.
- Mengirimkan telemetry secara berkala.
- Melaporkan status kesehatan perangkat.
- Menerima status keamanan.
- Mengontrol LED Matrix bawaan.
- Menjalankan inferensi AI lokal apabila kompatibilitas memungkinkan.

### 9.3 Laptop Responsibilities

Laptop bertanggung jawab untuk:

- Menyediakan WiFi hotspot.
- Menjalankan environment development.
- Menjalankan backend selama development.
- Menampilkan frontend dashboard.
- Menyimpan data pengujian.
- Menjalankan inferensi AI sebagai fallback.

### 9.4 Hardware Feasibility Gate

Sebelum menyatakan sistem siap menggunakan hardware nyata,
developer wajib memvalidasi:

1. Arduino UNO Q berhasil terhubung dengan hotspot laptop.
2. Interface WiFi dapat diidentifikasi.
3. RSSI aktual dapat dibaca secara berulang.
4. Data RSSI memiliki timestamp.
5. Arduino dan laptop dapat berkomunikasi.
6. LED Matrix dapat dikontrol melalui sketch atau Bridge.
7. Perubahan lingkungan menghasilkan variasi sinyal yang terukur.
8. Hotspot tetap bekerja tanpa internet apabila diperlukan.

Apabila salah satu pengujian gagal, dokumentasikan blocker dan
gunakan fallback yang relevan.

Jangan mengklaim hardware integration berhasil hanya karena
software simulation berhasil.

---

## 10. System Architecture

### 10.1 High-Level Architecture

```text
                  LAPTOP WIFI HOTSPOT
                          |
                    WiFi RF Signal
                          |
                 Environmental Change
                          |
                          v
                  +---------------+
                  | Arduino UNO Q |
                  +---------------+
                          |
                   RSSI Acquisition
                          |
                    Telemetry Data
                          |
                          v
                  +---------------+
                  | FastAPI Backend|
                  +---------------+
                          |
                   Signal Processing
                          |
                  AI Anomaly Detection
                          |
                  Security State Machine
                          |
             +------------+------------+
             |            |            |
             v            v            v
        Dashboard      SQLite      LED Matrix
        WebSocket      Events      Arduino
```

### 10.2 Architecture Components

Sistem terdiri dari tiga komponen utama:

1. Frontend.
2. Backend.
3. Arduino UNO Q application.

Ketiga komponen dikembangkan dalam satu Git repository.

### 10.3 Deployment Strategy

#### Development Mode

Backend dan frontend dijalankan pada laptop.

Arduino belum wajib terhubung selama pengembangan software.

#### Hardware Mode

Arduino UNO Q melakukan pembacaan RSSI dan mengirimkan telemetry
ke backend melalui jaringan lokal.

Backend menjalankan signal processing, machine learning,
security state management, dan event storage.

Frontend menerima pembaruan data melalui WebSocket.

#### Edge Deployment

Pemindahan backend atau inference engine ke Linux ARM64 Arduino
UNO Q menjadi target tambahan apabila kompatibilitas hardware,
dependencies, jaringan, dan waktu memungkinkan.

Untuk menjaga kelayakan hackathon, backend inference di laptop
merupakan fallback resmi yang tetap menggunakan data sensing
nyata dari Arduino UNO Q.

### 10.4 Communication

- Arduino to Backend: HTTP telemetry.
- Backend to Frontend: WebSocket.
- Frontend to Backend: REST API.
- Backend to Arduino: status keamanan melalui telemetry response.
- Python to MCU: Arduino Bridge sesuai dukungan App Lab.

Tidak menggunakan MQTT, Redis, Kafka, atau message broker
tambahan pada tahap MVP.

---

## 11. Technology Stack

### 11.1 Frontend

| Technology        | Purpose                      |
| ----------------- | ---------------------------- |
| React             | UI framework                 |
| TypeScript        | Type safety                  |
| Vite              | Build tool                   |
| Tailwind CSS      | Styling                      |
| Three.js          | 3D visualization             |
| React Three Fiber | React 3D integration         |
| React Three Drei  | 3D utilities                 |
| Framer Motion     | UI animation                 |
| Recharts          | Signal visualization         |
| Lucide React      | Icons                        |
| Zustand           | Lightweight state management |
| WebSocket         | Real-time telemetry          |

Gunakan library yang telah terinstal apabila dibutuhkan.

Tidak wajib menggunakan seluruh library jika terdapat solusi
yang lebih sederhana.

### 11.2 Backend

| Technology   | Purpose                |
| ------------ | ---------------------- |
| Python 3.12  | Programming language   |
| FastAPI      | REST API dan WebSocket |
| Uvicorn      | Application server     |
| Pydantic     | Data validation        |
| NumPy        | Numerical processing   |
| SciPy        | Signal processing      |
| Scikit-learn | Machine learning       |
| SQLite       | Event storage          |
| UV           | Dependency management  |

Gunakan SQLite bawaan Python apabila sudah mencukupi kebutuhan MVP.

SQLAlchemy dan Aiosqlite bersifat opsional untuk menghindari
kompleksitas yang tidak diperlukan.

### 11.3 Device

| Technology           | Purpose                        |
| -------------------- | ------------------------------ |
| Arduino UNO Q        | Hardware platform              |
| Arduino App Lab      | Device application development |
| Python               | Linux-side application         |
| Arduino C++          | MCU sketch                     |
| Arduino Bridge       | MPU-MCU communication          |
| Linux WiFi interface | RSSI acquisition               |
| LED Matrix           | Physical security indicator    |

### 11.4 Testing

| Technology | Purpose                              |
| ---------- | ------------------------------------ |
| Pytest     | Backend unit dan integration testing |
| Vitest     | Frontend logic testing               |
| Playwright | End-to-end testing                   |
| Ruff       | Python linting                       |
| ESLint     | Frontend linting                     |

---

## 12. Project Structure

Project menggunakan pendekatan minimal modular monorepo.

Project root:

D:\Kuliah\LOMBA\hackaton HLM

```text
hackaton HLM/
│
├── apps/
│   ├── backend/
│   │   ├── app/
│   │   │   ├── __init__.py
│   │   │   ├── main.py
│   │   │   ├── config.py
│   │   │   ├── schemas.py
│   │   │   ├── wifi_reader.py
│   │   │   ├── sensing.py
│   │   │   ├── detector.py
│   │   │   ├── security.py
│   │   │   ├── storage.py
│   │   │   └── simulator.py
│   │   │
│   │   ├── tests/
│   │   │   ├── test_detector.py
│   │   │   ├── test_security.py
│   │   │   └── test_api.py
│   │   │
│   │   ├── .venv/
│   │   ├── .env.example
│   │   ├── pyproject.toml
│   │   └── uv.lock
│   │
│   └── frontend/
│       ├── public/
│       ├── src/
│       │   ├── components/
│       │   │   ├── DashboardHeader.tsx
│       │   │   ├── SecurityStatus.tsx
│       │   │   ├── SecurityScene.tsx
│       │   │   ├── SignalChart.tsx
│       │   │   ├── SensorMetrics.tsx
│       │   │   ├── DeviceStatus.tsx
│       │   │   └── EventHistory.tsx
│       │   │
│       │   ├── hooks/
│       │   │   └── useTelemetry.ts
│       │   │
│       │   ├── lib/
│       │   │   ├── api.ts
│       │   │   └── types.ts
│       │   │
│       │   ├── App.tsx
│       │   ├── main.tsx
│       │   └── index.css
│       │   │
│       ├── node_modules/
│       ├── package.json
│       ├── package-lock.json
│       └── vite.config.ts
│       │
├── device/
│   └── uno-q/
│       ├── app.yaml
│       ├── python/
│       │   ├── main.py
│       │   └── requirements.txt
│       └── sketch/
│           ├── sketch.ino
│           └── sketch.yaml
│
├── data/
│   ├── raw/
│   └── wiguard.db
│
├── models/
│
├── docs/
│   ├── PRD.md
│   ├── IMPLEMENTATION_PLAN.md
│   └── IMPLEMENTATION_STATUS.md
│
├── references/
│   ├── ruview/
│   ├── if-i-wi-fi/
│   └── arduino-app-bricks-examples/
│
├── scripts/
│   ├── dev.ps1
│   └── test.ps1
│
├── tests/
│   └── e2e/
│       └── security.spec.ts
│
├── .agent/
├── .agents/
├── .claude/
├── .codex/
├── .vscode/
├── .gitignore
├── .mcp.json
├── AGENTS.md
└── README.md
```

### 12.1 Structure Rules

1. Backend tidak menggunakan banyak submodule directory.
2. Satu file memiliki satu tanggung jawab yang jelas.
3. API sederhana dapat langsung didefinisikan pada main.py.
4. Frontend menggunakan single-page dashboard.
5. React Router tidak dibutuhkan untuk MVP.
6. Tidak menggunakan folder pages, layouts, features, dan stores
   secara terpisah apabila belum diperlukan.
7. Frontend components hanya dibuat untuk bagian UI yang bermakna.
8. Tidak membuat file kosong hanya untuk memenuhi struktur.
9. Tidak membuat abstraction layer sebelum diperlukan.
10. Tidak mengubah atau menghapus konfigurasi AI agent yang ada.
11. Jangan mengubah repository di dalam references.
12. Database dan generated artifacts tidak dimasukkan ke Git.
13. Dependency lockfiles wajib dipertahankan.
14. Struktur Arduino mengikuti contoh resmi App Lab yang kompatibel.
15. Folder baru hanya dibuat apabila memberikan manfaat nyata.

Struktur tersebut merupakan target implementasi, bukan kewajiban
untuk membuat seluruh file sebelum development dimulai.

File konfigurasi bawaan Vite dan TypeScript tetap dipertahankan
meskipun tidak seluruhnya ditampilkan pada struktur di atas.

### 12.2 Backend Responsibilities

| File           | Responsibility                              |
| -------------- | ------------------------------------------- |
| main.py        | Application, REST API, WebSocket            |
| config.py      | Environment dan application configuration   |
| schemas.py     | Request dan response data models            |
| wifi_reader.py | Windows WiFi acquisition (`netsh`) & parser |
| sensing.py     | Telemetry validation, source & signal buffer|
| detector.py    | Calibration, features dan anomaly detection |
| security.py    | Away Mode dan security state machine        |
| storage.py     | SQLite (`sqlite3`) event persistence        |
| simulator.py   | Explicit synthetic telemetry generator      |

### 12.3 Frontend Responsibilities

| File                | Responsibility                            |
| ------------------- | ----------------------------------------- |
| App.tsx             | Dashboard composition                     |
| DashboardHeader.tsx | Branding dan connection information       |
| SecurityStatus.tsx  | Security status dan Away Mode             |
| SecurityScene.tsx   | Illustrative 3D visualization             |
| SignalChart.tsx     | Real-time RSSI chart                      |
| SensorMetrics.tsx   | RSSI, variance, motion dan anomaly score  |
| DeviceStatus.tsx    | Arduino connection dan device health      |
| EventHistory.tsx    | Security event history                    |
| useTelemetry.ts     | WebSocket lifecycle dan telemetry updates |
| api.ts              | REST API client                           |
| types.ts            | Shared frontend data contracts            |

---

## 13. Functional Requirements

### FR-01 — Device Connectivity

Priority: P0

Description:

Sistem harus dapat menerima telemetry dari Arduino UNO Q melalui
jaringan lokal.

Requirements:

- Device ID.
- Connection status.
- Last seen timestamp.
- WiFi interface information jika tersedia.
- Sampling rate aktual.
- Automatic stale/offline detection.

Acceptance Criteria:

- Dashboard menampilkan perangkat sebagai connected ketika
  telemetry valid diterima.
- Perangkat berubah menjadi offline apabila telemetry tidak
  diterima dalam batas waktu yang ditetapkan.
- Data lama tidak dianggap sebagai kondisi keamanan terkini.

### FR-02 — RSSI Acquisition (Laptop-First & Arduino UNO Q)

Priority: P0

Description:

Sistem harus mendukung akuisisi kekuatan sinyal WiFi dari tiga sumber independen (`SIMULATION`, `LAPTOP_LIVE`, `ARDUINO_LIVE`) melalui satu unified telemetry contract dan satu pipeline pemrosesan bersama:

- **SIMULATION** (P0): Telemetri sintetis deterministik untuk pengembangan software dan pengujian otomatis.
- **LAPTOP_LIVE** (P0): Pengukuran WiFi nyata dari adapter WiFi laptop Windows (`netsh wlan show interfaces`) tanpa memerlukan Arduino. Membutuhkan koneksi ke Access Point yang dapat diamati (hotspot laptop sendiri bukan link sensing mandiri).
- **ARDUINO_LIVE** (P0): Pengukuran RSSI nyata dari sisi Linux Arduino UNO Q (`iw` / `/proc/net/wireless`) untuk integrasi hardware final.

Requirements:

- RSSI langsung (`rssi_dbm`) dibedakan secara eksplisit dari RSSI estimasi (`estimated_rssi_dbm`).
- Timestamp ISO-8601 UTC, `device_id`, `source`, `radio_link_id` (non-sensitif), `measurement_type`, `sample_seq`, dan status `valid`.
- Configurable sampling interval (target 2–5 Hz jika didukung hardware; pada Windows `netsh` teramati ~1.58 Hz pada interval 500 ms dengan overhead proses ~122–248 ms).
- Nilai RSSI numerik yang berulang identik dari polling yang sukses **tidak** otomatis dianggap sebagai *stale data*; pisahkan *fresh poll*, *repeated numeric RSSI*, *missing measurement*, *acquisition error*, dan *telemetry timeout*.
- Tidak boleh mengalihkan sumber `LIVE` ke `SIMULATION` secara diam-diam atau mengganti pembacaan gagal dengan angka acak.
- Pergantian sumber data wajib mereset buffer aktif, menonaktifkan Away Mode jika baseline tidak valid, dan menggunakan kalibrasi independen per `(source, device_id, radio_link_id)`.

Acceptance Criteria:

- Sistem menerima telemetri terpadu dari `SIMULATION`, `LAPTOP_LIVE`, maupun `ARDUINO_LIVE`.
- Data gagal baca ditandai `valid: false` dan tidak memicu crash atau nilai palsu.
- Sampling rate aktual diukur dan ditampilkan di dashboard.

### FR-03 — Real-Time Signal Monitoring

Priority: P0

Description:

Sistem harus menampilkan perubahan RSSI secara real-time.

Metrics:

- Current RSSI.
- Average RSSI.
- RSSI standard deviation.
- RSSI variance.
- Signal range.
- Motion score.
- Anomaly score jika model tersedia.

Acceptance Criteria:

- Grafik diperbarui ketika telemetry baru diterima.
- Grafik menggunakan rolling time window.
- Data lama dibatasi agar penggunaan memori tetap rendah.
- Tampilan menunjukkan disconnected apabila sensor offline.

### FR-04 — Environment Calibration

Priority: P0

Description:

Sistem mempelajari karakteristik sinyal pada lingkungan normal
sebelum melakukan pemantauan keamanan.

Requirements:

- Manual start calibration.
- Calibration progress.
- Baseline calculation.
- Minimum valid sample requirement.
- Calibration completion status.
- Recalibration.
- Invalid calibration handling.

Default calibration duration: minimum 60 seconds (maximum 120 seconds).

Target minimum: 100 valid RSSI samples.

Kalibrasi wajib memenuhi durasi minimum DAN jumlah sampel minimum. Jika belum terpenuhi pada 60 detik, kalibrasi diperpanjang otomatis hingga batas maksimum 120 detik atau melaporkan status *insufficient data*. Mode kalibrasi cepat (*quick demo*) hanya boleh diaktifkan secara eksplisit sebagai konfigurasi eksperimental berlabel. Baseline dipisahkan per `(source, device_id, radio_link_id)` dan kalibrasi laptop tidak boleh dipakai ulang untuk Arduino.

Acceptance Criteria:

- Pengguna dapat memulai kalibrasi.
- Sistem menampilkan progress.
- Baseline dihitung dari telemetry yang valid.
- Away Mode tidak dapat diaktifkan sebelum kalibrasi berhasil.
- Kalibrasi ulang tidak menghapus event history.
- Baseline tidak diperbarui otomatis ketika alarm sedang aktif.

### FR-05 — Motion Detection

Priority: P0

Description:

Sistem menganalisis perubahan karakteristik RSSI untuk menghasilkan
indikasi aktivitas atau pergerakan.

Detection Inputs:

- Rolling RSSI variance.
- Standard deviation.
- Mean deviation from baseline.
- Peak-to-peak variation.
- Average signal change.
- Valid sample count.

Output:

- Motion score antara 0 dan 1.
- Activity indication.
- Signal quality status.

Motion score merupakan skor indikator aktivitas, bukan probabilitas
bahwa seseorang benar-benar berada di area tersebut.

Acceptance Criteria:

- Sistem menghasilkan motion score dari data aktual.
- Noise singkat tidak langsung menghasilkan alarm.
- Perubahan yang konsisten dapat memicu activity indication.
- Kondisi sensor offline tidak dianggap sebagai motion event.

### FR-06 — AI Anomaly Detection

Priority: P0

Description:

Sistem menggunakan machine learning untuk mendeteksi karakteristik
sinyal yang menyimpang dari pola lingkungan normal.

Primary Algorithm:

Isolation Forest.

Fallback Algorithm:

Robust Adaptive Threshold.

Requirements:

- Baseline feature collection.
- Model training menggunakan baseline normal.
- Real-time inference.
- Normalized anomaly score.
- Configurable threshold.
- Detection method indicator.

Acceptance Criteria:

- Model dapat dilatih menggunakan data baseline.
- Model menghasilkan anomaly score berdasarkan signal features.
- Sistem menggunakan fallback apabila data training tidak cukup
  atau model tidak tersedia.
- Dashboard menampilkan algoritma yang benar-benar aktif.
- Sistem tidak menampilkan label AI model aktif apabila hanya
  menjalankan statistical threshold.

### FR-07 — Away Mode

Priority: P0

Description:

Pengguna dapat mengaktifkan mode keamanan ketika rumah ditinggalkan.

Requirements:

- Arm security.
- Disarm security.
- Calibration readiness validation.
- Device connectivity validation.
- Security mode indicator.
- Alert generation only when armed.

Acceptance Criteria:

- Away Mode hanya aktif setelah sensor dan kalibrasi siap.
- Ketika disarmed, telemetry tetap dapat dipantau.
- Ketika armed, anomali yang memenuhi syarat menghasilkan alert.
- Ketika sensor offline, sistem menampilkan monitoring unavailable.

### FR-08 — Security Decision Engine

Priority: P0

Description:

Sistem menggabungkan kondisi perangkat, hasil deteksi, status
kalibrasi, dan Away Mode untuk menentukan status keamanan.

Security States:

- OFFLINE
- CALIBRATING
- READY
- ARMED_NORMAL
- ACTIVITY_DETECTED
- ALERT
- DISARMED

Acceptance Criteria:

- Transisi status bersifat konsisten.
- Status offline memiliki prioritas terhadap status monitoring.
- Alert membutuhkan perubahan yang berlangsung secara konsisten.
- Alert berulang tidak memenuhi event history secara berlebihan.

### FR-09 — Security Alert

Priority: P0

Description:

Sistem menghasilkan peringatan ketika mendeteksi anomali sinyal
yang memenuhi kriteria keamanan.

Alert Information:

- Event ID.
- Timestamp.
- Severity.
- Motion score.
- Anomaly score.
- Device ID.
- Detection method.
- Data source.
- Event description.

Alert Message Example:

"Indikasi aktivitas tidak wajar terdeteksi.
Silakan periksa kondisi rumah melalui CCTV."

Acceptance Criteria:

- Alert muncul pada dashboard secara real-time.
- Alert tersimpan dalam database.
- Alert tidak menyatakan bahwa pencuri telah terdeteksi.
- Alert dapat diakui oleh pengguna.
- Alert memiliki cooldown untuk mencegah duplikasi berlebihan.

### FR-10 — LED Matrix Indicator

Priority: P0

Description:

Arduino UNO Q menampilkan status keamanan melalui LED Matrix bawaan.

| Security State    | LED Pattern               |
| ----------------- | ------------------------- |
| OFFLINE           | X                         |
| CALIBRATING       | Loading animation         |
| READY             | Checkmark                 |
| ARMED_NORMAL      | Shield or lock symbol     |
| ACTIVITY_DETECTED | Activity animation        |
| ALERT             | Blinking exclamation mark |
| DISARMED          | Open lock or idle symbol  |

Acceptance Criteria:

- LED Matrix mengikuti security state.
- Perubahan status dapat diterima oleh Arduino.
- Jika komunikasi backend terputus, LED Matrix tidak terus
  menampilkan status aman yang sudah kedaluwarsa.
- Pola LED harus dapat ditampilkan pada resolusi hardware aktual.

### FR-11 — Event History

Priority: P0

Description:

Sistem menyimpan riwayat kejadian keamanan menggunakan SQLite.

Event Types:

- Device connected.
- Device disconnected.
- Calibration started.
- Calibration completed.
- Away Mode activated.
- Away Mode deactivated.
- Activity detected.
- Security alert.
- Alert acknowledged.

Acceptance Criteria:

- Event tetap tersedia setelah halaman di-refresh.
- Event memiliki timestamp.
- Event dapat diurutkan dari terbaru.
- Event simulasi dibedakan dari event nyata.

### FR-12 — 3D Security Observatory

Priority: P1

Description:

Dashboard menampilkan visualisasi 3D yang menggambarkan kondisi
lingkungan pemantauan.

Visual Elements:

- Wireframe room.
- Perspective floor grid.
- Wireless field animation.
- Sensor indicators.
- Activity pulse.
- Security status.
- Symbolic human activity indicator jika diperlukan.

Acceptance Criteria:

- Visualisasi merespons security state secara real-time.
- Warna visual berubah sesuai status.
- Animasi tidak menghambat dashboard.
- Visualisasi diberi keterangan sebagai representasi status.
- Visualisasi tidak dianggap sebagai posisi manusia yang terukur.

Jika WebGL tidak tersedia, dashboard harus tetap dapat berfungsi
menggunakan visualisasi 2D.

### FR-13 — CCTV Support

Priority: P1

Description:

Sistem membantu pengguna melakukan verifikasi keamanan melalui CCTV
yang telah tersedia.

MVP Requirements:

- CCTV external link jika dikonfigurasi.
- Recommendation to verify security alerts.
- CCTV integration placeholder yang diberi label jelas.

Tidak perlu membuat video stream palsu atau mengklaim CCTV
terintegrasi apabila belum tersedia.

### FR-14 — Simulation Mode

Priority: P1

Description:

Sistem menyediakan synthetic telemetry untuk pengembangan software
dan demonstrasi ketika hardware belum tersedia.

Simulation Scenarios:

- Stable environment.
- Normal signal noise.
- Short disturbance.
- Sustained activity.
- Device disconnected.

Acceptance Criteria:

- Simulation Mode diberi label permanen dan jelas.
- Data sintetis tidak ditampilkan sebagai data nyata.
- Live Mode dan Simulation Mode tidak mencampurkan telemetry.
- Baseline hasil simulasi tidak digunakan untuk Live Mode.
- Riwayat simulasi dibedakan dari riwayat Live Mode.

---

## 14. AI and Signal Processing

### 14.1 AI Objective

Mendeteksi pola perubahan sinyal WiFi yang menyimpang dari
karakteristik lingkungan normal.

Model tidak bertujuan mengidentifikasi manusia, lokasi tubuh,
identitas, maupun niat seseorang.

### 14.2 Processing Pipeline

```text
Raw RSSI Samples
       |
       v
Data Validation
       |
       v
Rolling Signal Buffer
       |
       v
Signal Smoothing
       |
       v
Feature Extraction
       |
       v
Baseline Comparison
       |
       v
Isolation Forest / Adaptive Threshold
       |
       v
Motion and Anomaly Scores
       |
       v
Temporal Validation
       |
       v
Security Decision Engine
       |
       v
Alert and Visualization
```

### 14.3 Input Data

```json
{
  "device_id": "uno-q-001",
  "timestamp": "2026-11-28T05:00:00Z",
  "rssi_dbm": -52,
  "source": "live"
}
```

### 14.4 Feature Extraction

| Feature                   | Description                                 |
| ------------------------- | ------------------------------------------- |
| Mean                      | Rata-rata RSSI                              |
| Standard Deviation        | Tingkat variasi RSSI                        |
| Variance                  | Variasi kekuatan sinyal                     |
| Signal Range              | Selisih nilai maksimum dan minimum          |
| Mean Absolute Difference  | Rata-rata perubahan antarsample             |
| Baseline Deviation        | Penyimpangan dari baseline                  |
| Median Absolute Deviation | Ukuran variasi yang robust terhadap outlier |

Tidak perlu menggunakan seluruh fitur apabila pengujian menunjukkan
bahwa subset fitur yang lebih sederhana sudah mencukupi.

### 14.5 Initial Detection Configuration

| Parameter                   | Initial Value                          |
| --------------------------- | -------------------------------------- |
| Sampling Interval           | 200–500 ms (terukur ~1.58 Hz di netsh) |
| Calibration Min / Max       | 60 seconds / 120 seconds               |
| Minimum Calibration Samples | 100 valid samples                      |
| Rolling Feature Window      | 5 seconds (time-based, configurable)   |
| Median Filter               | Configurable (default 3–5 samples/off) |
| Maximum Signal History      | 120 seconds                            |
| Motion Threshold            | 0.60                                   |
| Anomaly Threshold           | 0.75                                   |
| Alert Persistence           | 3 seconds (configurable)               |
| Alert Cooldown              | 15 seconds                             |
| Device Offline Timeout      | 5 seconds (monotonic timing)           |

Nilai tersebut merupakan konfigurasi awal untuk development,
bukan hasil penelitian atau parameter yang telah tervalidasi.

Threshold wajib disesuaikan berdasarkan hasil pengujian nyata.

### 14.6 Isolation Forest

Isolation Forest digunakan sebagai metode unsupervised anomaly
detection.

Training menggunakan feature windows dari data kalibrasi lingkungan
normal.

Gunakan model ringan dengan random state yang konsisten.

Jika jumlah feature windows belum mencukupi, gunakan adaptive
threshold dan tampilkan status model yang sesuai.

Model tidak perlu menggunakan GPU maupun deep learning.

### 14.7 Fallback Strategy

Apabila Isolation Forest tidak dapat digunakan:

1. Hitung baseline signal statistics.
2. Hitung deviasi terhadap baseline.
3. Gunakan robust threshold.
4. Terapkan temporal persistence.
5. Hasilkan activity indication.
6. Jalankan security decision engine.

Fallback tidak boleh dipresentasikan sebagai Isolation Forest
yang berhasil berjalan.

### 14.8 Model Output

```json
{
  "motion_score": 0.82,
  "anomaly_score": 0.91,
  "activity_detected": true,
  "detection_method": "isolation_forest",
  "model_status": "trained",
  "data_source": "live"
}
```

Contoh JSON tersebut hanya menjelaskan struktur data dan bukan
hasil pengujian nyata.

Anomaly score harus dinormalisasi secara konsisten. Nilai tersebut
bukan probabilitas keberadaan manusia atau probabilitas pencurian.

---

## 15. API Requirements

Gunakan API sederhana dengan jumlah endpoint minimal.

Base URL:

http://localhost:8000

### 15.1 REST API

| Method | Endpoint               | Purpose                     |
| ------ | ---------------------- | --------------------------- |
| GET    | /api/health            | Backend health              |
| GET    | /api/status            | Current system status       |
| GET    | /api/device            | Arduino device status       |
| POST   | /api/telemetry         | Receive unified RSSI telemetry |
| POST   | /api/source            | Switch active data source      |
| POST   | /api/calibration/start | Start calibration           |
| POST   | /api/calibration/reset | Reset calibration           |
| POST   | /api/security/arm      | Activate Away Mode          |
| POST   | /api/security/disarm   | Deactivate Away Mode        |
| GET    | /api/events            | Retrieve event history      |
| POST   | /api/events/{id}/ack   | Acknowledge event           |
| GET    | /api/config            | Get detection configuration |
| POST   | /api/simulation/start  | Start simulation            |
| POST   | /api/simulation/stop   | Stop simulation             |

Endpoint simulation hanya diperlukan apabila fitur Simulation Mode
diimplementasikan.

### 15.2 WebSocket

Endpoint:

/ws/telemetry

Purpose:

- Real-time RSSI.
- Motion score.
- Anomaly score.
- Calibration progress.
- Device status.
- Security state.
- Security alerts.

### 15.3 Example Telemetry Broadcast

```json
{
  "type": "telemetry",
  "timestamp": "2026-11-28T05:00:00Z",
  "device": {
    "id": "uno-q-001",
    "connected": true
  },
  "signal": {
    "rssi_dbm": -52,
    "mean": -51.4,
    "variance": 2.8
  },
  "detection": {
    "motion_score": 0.12,
    "anomaly_score": 0.18,
    "method": "isolation_forest"
  },
  "security": {
    "armed": true,
    "state": "ARMED_NORMAL"
  },
  "source": "live"
}
```

### 15.4 Device Control

Response dari endpoint telemetry dapat menyertakan:

```json
{
  "accepted": true,
  "security_state": "ARMED_NORMAL",
  "led_pattern": "shield"
}
```

Arduino menggunakan response tersebut untuk memperbarui LED Matrix.

Pendekatan ini menghindari kebutuhan membuat communication protocol
tambahan khusus untuk pengiriman status keamanan.

---

## 16. Database Requirements

Gunakan satu SQLite database.

Location:

data/wiguard.db

### 16.1 Events Table

| Column           | Type             |
| ---------------- | ---------------- |
| id               | TEXT PRIMARY KEY |
| timestamp        | TEXT             |
| event_type       | TEXT             |
| severity         | TEXT             |
| description      | TEXT             |
| device_id        | TEXT             |
| motion_score     | REAL NULLABLE    |
| anomaly_score    | REAL NULLABLE    |
| detection_method | TEXT             |
| data_source      | TEXT             |
| acknowledged     | INTEGER          |

### 16.2 Storage Principles

- Simpan security events secara persisten.
- Jangan menyimpan seluruh telemetry ke database secara default.
- Gunakan rolling memory buffer untuk telemetry real-time.
- Simpan raw telemetry sebagai CSV apabila diperlukan untuk pengujian.
- Pisahkan data live dan simulation.
- Gunakan parameterized SQL queries.
- Jangan menggunakan database server eksternal.

---

## 17. UI/UX Design Specification

### 17.1 Design Direction

Visual direction:

Futuristic Security Observatory.

Primary reference:

RuView dashboard.

Dashboard harus terlihat seperti sebuah sistem pemantauan keamanan
profesional, bukan template admin dashboard generik.

Design characteristics:

- Dark mode.
- High-density telemetry yang tetap mudah dibaca.
- Strong visual hierarchy.
- Futuristic but functional.
- Minimal decorative elements.
- Real-time visualization.
- Consistent spacing.
- Clear system status.
- Responsive desktop-first layout.

### 17.2 Design Tokens

| Token                | Value   |
| -------------------- | ------- |
| Background Primary   | #080D16 |
| Background Secondary | #0D1522 |
| Panel Background     | #111C2B |
| Border               | #243247 |
| Text Primary         | #E6EDF5 |
| Text Secondary       | #8B9CB4 |
| Primary Accent       | #36D6A0 |
| Signal Accent        | #38BDF8 |
| Warning              | #F59E0B |
| Danger               | #EF4444 |
| Offline              | #64748B |

Typography:

- Inter or locally available system sans-serif.
- Monospace for telemetry values.
- Tabular numbers for real-time metrics.

Font tidak boleh membutuhkan internet agar dashboard dapat berjalan
secara offline.

### 17.3 Main Dashboard Layout

```text
+----------------------------------------------------------------+
| WiGuard AI    Security Observatory    LIVE    Arduino Connected |
+----------------------------------------------------------------+
| Away Mode       Security Status       Calibration       Settings|
+----------------------------------------------------------------+
|                                             | Current RSSI      |
|                                             | -52 dBm           |
|                                             +-------------------+
|          3D SECURITY OBSERVATORY            | Motion Score      |
|                                             | 0.12              |
|           Wireless Sensing Field            +-------------------+
|                                             | Anomaly Score     |
|           Illustrative Room View            | 0.18              |
|                                             +-------------------+
|                                             | Signal Variance   |
+---------------------------------------------+-------------------+
|                                                                |
|                    REAL-TIME RSSI CHART                         |
|                                                                |
+---------------------------------------------+-------------------+
| SECURITY EVENT HISTORY                      | DEVICE HEALTH     |
|                                             |                   |
| Latest Activity                             | Arduino UNO Q     |
| Security Alerts                             | Sample Rate       |
| Calibration Events                          | Last Seen         |
+---------------------------------------------+-------------------+
```

Jika fitur 3D belum siap, gunakan visualisasi 2D yang lebih ringan
tanpa mengubah fungsi utama dashboard.

### 17.4 Main UI Components

#### Dashboard Header

Menampilkan:

- Product logo.
- Product name.
- System status.
- Live or Simulation Mode.
- Arduino connection indicator.

#### Security Control

Menampilkan:

- Activate Away Mode.
- Disarm Security.
- Start Calibration.
- Calibration progress.
- Current security state.

#### Security Observatory

Menampilkan:

- 3D wireframe room.
- Wireless signal animation.
- Visual activity indicator.
- Current detection state.

#### Sensor Metrics

Menampilkan:

- Current RSSI.
- Signal variance.
- Motion score.
- Anomaly score.
- Detection method.

#### Signal Chart

Menampilkan:

- Real-time RSSI history.
- Baseline reference.
- Activity markers.
- Alert markers.

#### Event History

Menampilkan:

- Event time.
- Severity.
- Description.
- Source.
- Acknowledge action.

#### Device Health

Menampilkan:

- Device name.
- Connection status.
- Sampling rate.
- Last seen.
- Signal validity.
- Active detection algorithm.

### 17.5 Security State Visual Mapping

| State             | Color   | UI Behavior            |
| ----------------- | ------- | ---------------------- |
| OFFLINE           | Gray    | Connection unavailable |
| CALIBRATING       | Cyan    | Progress indicator     |
| READY             | Green   | Ready to arm           |
| ARMED_NORMAL      | Green   | Stable monitoring      |
| ACTIVITY_DETECTED | Amber   | Activity pulse         |
| ALERT             | Red     | Prominent alert        |
| DISARMED          | Neutral | Monitoring only        |

Status tidak boleh dibedakan berdasarkan warna saja.

Gunakan kombinasi teks, ikon, dan warna.

### 17.6 Anti AI Slop Rules

Frontend tidak boleh menggunakan:

- Excessive gradients.
- Excessive rounded cards.
- Random decorative icons.
- Unnecessary glassmorphism.
- Giant marketing hero section.
- Generic SaaS dashboard layout.
- Excessive whitespace.
- Fake analytics.
- Fake camera feeds.
- Fake human tracking.
- Arbitrary confidence percentages.
- Animation without functional meaning.

Prioritaskan:

- Functional design.
- Readability.
- Consistent typography.
- Clear visual hierarchy.
- Meaningful animation.
- Real telemetry.
- Professional visual appearance.
- Fast rendering.

---

## 18. User Flow

### 18.1 Initial Setup

```text
Open Dashboard
      |
      v
Connect Arduino UNO Q
      |
      v
Verify Device Status
      |
      v
Start Calibration
      |
      v
Learn Normal Environment
      |
      v
Calibration Completed
      |
      v
Activate Away Mode
      |
      v
Real-Time Monitoring
```

### 18.2 Security Alert Flow

```text
Away Mode Active
      |
      v
RSSI Changes
      |
      v
Signal Feature Analysis
      |
      v
Anomaly Detection
      |
      v
Temporal Validation
      |
      v
Possible Security Event
      |
      +------------------+
      |                  |
      v                  v
Dashboard Alert      LED Matrix Alert
      |
      v
Save Event History
      |
      v
User Verifies CCTV
      |
      v
Acknowledge Alert
```

### 18.3 Device Disconnection Flow

```text
Telemetry Timeout
      |
      v
Device Offline
      |
      v
Monitoring Unavailable
      |
      v
Display Offline Warning
      |
      v
Reconnect Device
      |
      v
Validate Signal and Calibration
      |
      v
Resume Monitoring or Recalibrate
```

---

## 19. Non-Functional Requirements

### 19.1 Performance

- Dashboard harus berjalan lancar pada laptop development.
- Target dashboard rendering minimal 30 FPS jika WebGL tersedia.
- Telemetry processing harus lebih cepat daripada sampling interval.
- Target dashboard update maksimal satu detik setelah backend
  menerima telemetry valid.
- Target alert maksimal lima detik setelah anomali yang memenuhi
  syarat berlangsung secara konsisten.

Seluruh performance target harus diuji, bukan diasumsikan tercapai.

### 19.2 Reliability

- WebSocket automatic reconnection.
- Device offline detection.
- Invalid telemetry rejection.
- Graceful error handling.
- Event persistence.
- Calibration validation.
- Bounded telemetry history.
- No application crash during normal operation.

### 19.3 Usability

- Pengguna dapat memahami status keamanan tanpa pengetahuan AI.
- Away Mode dapat diaktifkan melalui satu kontrol utama.
- Status sensor dan kalibrasi selalu terlihat.
- Alert memberikan tindakan yang dapat dilakukan.
- Error message mudah dipahami.

### 19.4 Security

- Backend hanya diekspos pada jaringan lokal yang dibutuhkan.
- Validasi seluruh telemetry payload.
- Batasi device ID yang diterima.
- Gunakan device token sederhana apabila memungkinkan.
- Gunakan parameterized SQL.
- Jangan menyimpan kredensial dalam source code.
- Jangan mengekspos sistem ke internet publik pada MVP.
- Batasi CORS ke frontend yang digunakan.

Device token dan HTTP lokal bukan pengganti keamanan jaringan
produksi. MVP tidak boleh diposisikan sebagai sistem keamanan
rumah siap produksi.

### 19.5 Offline Capability

Sistem harus dapat berjalan melalui jaringan lokal tanpa membutuhkan:

- Cloud AI API.
- External LLM API.
- External CDN.
- Remote database.
- Internet-based font.
- Online authentication.

Seluruh dependencies dan aset yang diperlukan harus disiapkan
sebelum jaringan internet tidak tersedia.

Kemampuan hotspot dan deployment Arduino dalam kondisi offline
harus diuji secara langsung.

### 19.6 Maintainability

- Minimal project structure.
- Readable code.
- Consistent naming.
- Type-safe interfaces.
- Small focused modules.
- No unnecessary abstraction.
- Reusable components hanya ketika dibutuhkan.
- Clear setup documentation.

---

## 20. Testing Strategy

### 20.1 Backend Testing

Wajib menguji:

- RSSI validation.
- Rolling window.
- Feature extraction.
- Calibration.
- Anomaly scoring.
- Statistical fallback.
- Away Mode.
- Security state transitions.
- Alert persistence.
- Alert cooldown.
- SQLite persistence.
- Device offline detection.
- REST API.
- WebSocket telemetry.
- Live and simulation separation.

### 20.2 Frontend Testing

Wajib menguji:

- Dashboard rendering.
- WebSocket connection.
- Telemetry updates.
- Security state rendering.
- Away Mode control.
- Calibration progress.
- Event history.
- Device offline warning.
- Live and Simulation Mode labels.

### 20.3 Hardware Testing

| Test ID | Scenario                                   |
| ------- | ------------------------------------------ |
| H01     | Arduino connects to laptop hotspot         |
| H02     | Arduino reads actual RSSI                  |
| H03     | Arduino sends telemetry                    |
| H04     | Backend receives telemetry                 |
| H05     | Dashboard receives real-time data          |
| H06     | Empty environment calibration              |
| H07     | Person moves within sensing area           |
| H08     | Person moves behind visual obstruction     |
| H09     | Environment returns to baseline            |
| H10     | Arduino LED Matrix displays security state |
| H11     | WiFi connection is disconnected            |
| H12     | Arduino reconnects                         |
| H13     | Local operation without internet           |

H08 merupakan pengujian kelayakan, bukan jaminan bahwa sistem
mampu mendeteksi aktivitas melalui semua jenis penghalang.

### 20.4 End-to-End Testing

Skenario utama:

```text
Arduino Connected
    -> RSSI Received
    -> Calibration Completed
    -> Away Mode Activated
    -> Activity Detected
    -> Security Alert Created
    -> Dashboard Updated
    -> LED Matrix Updated
    -> Event Stored
```

Core E2E wajib menggunakan hardware nyata sebelum status
hardware-validated diberikan.

Simulation E2E dapat digunakan untuk memvalidasi software, tetapi
tidak menggantikan pengujian hardware.

### 20.5 Detection Evaluation

Jika waktu memungkinkan, lakukan minimal:

- 10 percobaan lingkungan normal tanpa gerakan.
- 10 percobaan aktivitas manusia.
- Pengujian dengan dan tanpa penghalang visual.
- Pengujian koneksi perangkat terputus.

Catat kondisi percobaan, posisi perangkat, timestamp, ground truth,
dan hasil deteksi.

Metrics:

- True positive.
- True negative.
- False positive.
- False negative.
- Precision.
- Recall.
- F1-score.
- Detection latency.

Gunakan data pengujian yang berbeda dari data kalibrasi.

Jika jumlah pengujian terbatas, laporkan hasil sebagai pengujian
awal, bukan bukti bahwa sistem siap digunakan sebagai perangkat
keamanan produksi.

---

## 21. Success Metrics

### 21.1 Technical Metrics

| Metric                         | MVP Target                 |
| ------------------------------ | -------------------------- |
| Real RSSI Acquisition          | Functional                 |
| Arduino Connectivity           | Functional                 |
| Calibration                    | Functional                 |
| Real-Time Dashboard            | Functional                 |
| Security Alert                 | Functional                 |
| LED Matrix                     | Functional                 |
| Event Persistence              | Functional                 |
| Offline Detection              | Functional                 |
| Dashboard Update Latency       | <= 1 second target         |
| Detection Latency              | <= 5 seconds target        |
| Controlled Motion Recall       | >= 80% experimental target |
| Controlled False Positive Rate | <= 20% experimental target |
| Core Automated Tests           | All pass                   |
| Core Hardware E2E              | Pass                       |

Recall dan false positive rate hanya merupakan target eksperimen
awal. Tidak boleh dilaporkan sebagai hasil apabila belum diukur.

### 21.2 Product Success

MVP dianggap memiliki nilai produk apabila pengguna dapat:

1. Menyiapkan sistem dengan mudah.
2. Memahami status keamanan rumah.
3. Mengaktifkan Away Mode.
4. Menerima indikasi aktivitas mencurigakan.
5. Melakukan verifikasi keamanan melalui CCTV.

### 21.3 Hackathon Success

- Solusi memiliki permasalahan masyarakat yang jelas.
- Arduino UNO Q digunakan dalam alur inti.
- Terdapat implementasi teknologi sensing nyata.
- Terdapat penggunaan AI yang dapat dijelaskan.
- Prototype dapat didemonstrasikan secara langsung.
- Visualisasi membantu juri memahami cara kerja produk.
- Keterbatasan sistem dijelaskan secara transparan.

---

## 22. Development Roadmap

Total development allocation: 300 minutes.

### M0 — Environment Preparation

Status: Partially completed / pending final verification.

Activities:

- Git initialization.
- Backend environment.
- Frontend environment.
- Dependencies.
- Reference repositories.
- Project structure.
- Arduino App Lab availability.
- Offline readiness.

M0 dilakukan sebelum sesi pengembangan inti apabila peraturan
hackathon mengizinkan.

### M1 — Technical Research and Hardware Feasibility

Time allocation: 30 minutes.

Tasks:

- Inspect RuView reference.
- Inspect If-I-Wi-Fi reference.
- Inspect official Arduino examples.
- Validate hardware connectivity if available.
- Validate actual RSSI acquisition.
- Validate feasible communication method.
- Determine sampling interval.
- Determine hardware fallback strategy.

Deliverable:

- Technical feasibility decision.
- Hardware data contract.
- Known blockers.

Jika Arduino belum tersedia, lanjutkan software development
menggunakan simulator dan jadikan hardware validation sebagai
prioritas pertama ketika perangkat tersedia.

### M2 — Sensing and Calibration Engine

Time allocation: 35 minutes.

Tasks:

- Telemetry ingestion.
- Data validation.
- Rolling buffer.
- Signal smoothing.
- Feature extraction.
- Calibration baseline.
- Synthetic telemetry adapter.

Deliverable:

- Functional signal processing pipeline.

### M3 — AI and Security Engine

Time allocation: 40 minutes.

Tasks:

- Isolation Forest.
- Adaptive threshold fallback.
- Motion score.
- Anomaly score.
- Temporal persistence.
- Away Mode.
- Security state machine.
- Alert cooldown.

Deliverable:

- Functional detection and security engine.

### M4 — Backend Integration

Time allocation: 35 minutes.

Tasks:

- FastAPI endpoints.
- WebSocket broadcasting.
- SQLite event storage.
- Device health.
- Security control.
- Backend testing.

Deliverable:

- Functional backend API.

### M5 — Frontend Dashboard

Time allocation: 60 minutes.

Tasks:

- Dashboard layout.
- Design tokens.
- Security controls.
- Telemetry metrics.
- Real-time RSSI chart.
- Event history.
- Device status.
- 3D visualization if time permits.
- WebSocket integration.

Deliverable:

- Functional dashboard.

### M6 — Arduino UNO Q Integration

Time allocation: 35 minutes.

Tasks:

- RSSI acquisition application.
- Telemetry transmission.
- Error handling.
- Security state response.
- Arduino Bridge integration.
- LED Matrix patterns.
- Hardware E2E integration.

Deliverable:

- Functional Arduino application.

### M7 — Testing and Optimization

Time allocation: 35 minutes.

Tasks:

- Core backend tests.
- Frontend tests.
- E2E tests.
- Hardware calibration.
- Controlled motion experiments.
- False alarm evaluation.
- Performance improvements.
- Offline operation verification.

Deliverable:

- Test evidence and documented limitations.

### M8 — Hackathon Demo and Submission

Time allocation: 30 minutes.

Tasks:

- Prepare demo scenario.
- Prepare project explanation.
- Prepare architecture illustration.
- Prepare measured experimental results.
- Prepare README.
- Prepare submission.
- Prepare fallback demonstration.

Deliverable:

- Demonstration-ready MVP.

---

## 23. Demo Scenario

### 23.1 Scenario

Pemilik rumah meninggalkan rumah untuk mudik.

CCTV memiliki keterbatasan area pemantauan.

WiGuard AI digunakan sebagai lapisan keamanan tambahan.

### 23.2 Demonstration Sequence

1. Introduce the problem.
2. Show Arduino UNO Q and laptop.
3. Connect Arduino to the laptop hotspot.
4. Open the WiGuard AI dashboard.
5. Verify that RSSI data is received.
6. Calibrate the environment.
7. Activate Away Mode.
8. Ask a volunteer to move within the sensing area.
9. Show actual changes in RSSI.
10. Demonstrate anomaly detection when detected.
11. Show security alert.
12. Show Arduino LED Matrix response.
13. Show event history.
14. Explain CCTV verification.
15. Explain future development.

### 23.3 Preferred Demo

Lakukan demonstrasi dengan relawan bergerak di balik penghalang
visual yang telah diuji sebelumnya.

Penghalang tersebut digunakan untuk menunjukkan perbedaan antara
jangkauan visual kamera dan respons perubahan sinyal WiFi.

Jangan mengklaim kemampuan menembus tembok jika belum diuji.

### 23.4 Fallback Demo

Jika live hardware integration gagal:

- Tampilkan rekaman telemetry nyata sebelumnya jika tersedia.
- Gunakan replay mode apabila telah diimplementasikan.
- Gunakan Simulation Mode jika data nyata tidak tersedia.
- Jelaskan secara transparan bagian yang telah dan belum bekerja.

Simulation Mode bukan bukti keberhasilan hardware sensing.

---

## 24. Risks and Mitigation

| Risk                                       | Impact | Mitigation                                         |
| ------------------------------------------ | ------ | -------------------------------------------------- |
| RSSI access unavailable                    | High   | Inspect supported interfaces and official examples |
| RSSI sampling too slow                     | High   | Adjust window and detection parameters             |
| Signal changes insufficient                | High   | Reposition devices and recalibrate                 |
| WiFi interference                          | High   | Use stable test environment and robust baseline    |
| False positive                             | High   | Temporal validation and alert cooldown             |
| Stationary person undetected               | High   | Limit claims to activity indication                |
| Arduino unavailable during development     | High   | Device adapter and explicit simulation             |
| ARM64 dependencies unavailable             | High   | Run inference on laptop                            |
| Hotspot offline failure                    | High   | Verify local network before demo                   |
| LED Matrix integration failure             | Medium | Follow verified Arduino examples                   |
| WebGL unavailable                          | Medium | Provide 2D visualization                           |
| Development exceeds five hours             | High   | Prioritize core P0 features                        |
| Reference repositories unavailable offline | Medium | Prefetch required files                            |
| Accidental simulated data in Live Mode     | High   | Strict data-source separation                      |

---

## 25. Technical Limitations

WiGuard AI MVP menggunakan RSSI-based sensing.

RSSI merupakan pengukuran kekuatan sinyal yang diterima oleh
perangkat WiFi.

RSSI tidak memberikan informasi detail yang setara dengan
Channel State Information (CSI).

Karena itu, MVP memiliki keterbatasan:

1. Tidak dapat menentukan posisi manusia secara presisi.
2. Tidak dapat mengidentifikasi manusia secara individual.
3. Tidak dapat memastikan bahwa anomali disebabkan oleh manusia.
4. Tidak dapat membedakan pencuri dan penghuni.
5. Tidak dapat memastikan keberadaan manusia yang tidak bergerak.
6. Dipengaruhi perubahan lingkungan dan interferensi.
7. Kemampuan sensing melalui penghalang bergantung pada kondisi RF.
8. Satu pasangan transmitter dan receiver tidak menjamin cakupan
   seluruh rumah.
9. Membutuhkan kalibrasi pada lingkungan yang digunakan.
10. Tidak menggantikan sistem alarm keamanan yang telah tervalidasi.

Batasan tersebut wajib dipertahankan dalam dokumentasi, UI,
presentasi, dan demonstrasi.

---

## 26. Future Product Development

WiGuard AI dapat dikembangkan menjadi Wireless Spatial Intelligence
Platform.

### Phase 2 — Advanced Home Security

- Multi-device sensing.
- CSI-supported hardware.
- Multi-zone monitoring.
- CCTV RTSP integration.
- ONVIF integration.
- Push notifications.
- WhatsApp notifications.
- Remote dashboard.
- Improved anomaly detection.

### Phase 3 — Smart Home Intelligence

- Room occupancy estimation.
- Smart lighting.
- HVAC automation.
- Energy optimization.
- Home automation integration.

### Phase 4 — Elderly Care

- Daily activity monitoring.
- Prolonged inactivity indicators.
- Experimental fall detection.
- Privacy-friendly elderly monitoring.

Memerlukan hardware yang memadai, dataset yang relevan, dan validasi
khusus sebelum dapat digunakan untuk kebutuhan keselamatan.

### Phase 5 — Public Safety

- Building occupancy research.
- Emergency response research.
- Disaster rescue sensing research.
- Public facility monitoring.

### Phase 6 — Healthcare Research

- Contactless vital sign sensing research.
- Respiration monitoring research.
- Patient activity monitoring.

Fitur kesehatan memerlukan validasi ilmiah dan klinis yang sesuai.

---

## 27. Social Impact

WiGuard AI berpotensi memberikan manfaat berupa:

- Mendukung keamanan rumah masyarakat.
- Memberikan alternatif pemantauan tanpa kamera tambahan.
- Mengurangi kebutuhan pemasangan perangkat tambahan.
- Mendukung pemanfaatan teknologi AI dan IoT yang terjangkau.
- Meningkatkan kesadaran terhadap keamanan rumah.
- Membuka peluang pengembangan wireless sensing untuk kebutuhan
  sosial lainnya.

Potential Sustainable Development Goals:

- SDG 9: Industry, Innovation and Infrastructure.
- SDG 11: Sustainable Cities and Communities.

Dampak tersebut merupakan potensi produk dan bukan dampak sosial
yang telah diukur.

---

## 28. Open Source References

### 28.1 RuView

Repository:

https://github.com/ruvnet/ruview

Local Path:

references/ruview

Purpose:

- WiFi sensing research.
- Signal processing references.
- Wireless intelligence architecture.
- Dashboard visualization reference.
- Understanding CSI and RSSI limitations.

RuView digunakan sebagai referensi, bukan sebagai dependency wajib.

### 28.2 If-I-Wi-Fi

Repository:

https://github.com/vincenzoparente04/if-i-wi-fi

Local Path:

references/if-i-wi-fi

Purpose:

- Reference for Arduino UNO Q WiFi sensing.
- RSSI acquisition research.
- Signal processing reference.
- Device communication reference.

Implementasi aktual dan kompatibilitasnya wajib diperiksa dari
source code sebelum digunakan.

### 28.3 Arduino App Bricks Examples

Repository:

https://github.com/arduino/app-bricks-examples

Local Path:

references/arduino-app-bricks-examples

Purpose:

- Arduino App Lab application structure.
- Python integration.
- MCU integration.
- Bridge communication.
- LED Matrix implementation references.

### 28.4 Reference Usage Rules

- Inspect reference source code before implementation.
- Do not blindly copy complete repositories.
- Reuse only relevant implementations.
- Respect open source licenses.
- Preserve required copyright notices.
- Document external code attribution.
- Do not include unnecessary dependencies.
- Do not modify reference repositories directly.
- Verify that reference reuse complies with hackathon rules.

---

## 29. Development Guidelines for AI Coding Agent

AI coding agent wajib mengikuti PRD ini sebagai sumber acuan utama.

Development principles:

1. Understand existing project before making changes.
2. Inspect installed dependencies before adding new packages.
3. Read relevant repository references.
4. Implement the smallest working solution.
5. Prioritize end-to-end functionality.
6. Do not overengineer.
7. Do not introduce unnecessary architecture layers.
8. Do not create unnecessary folders or files.
9. Reuse installed dependencies.
10. Use clear naming conventions.
11. Validate inputs and outputs.
12. Handle errors gracefully.
13. Separate Live Mode and Simulation Mode.
14. Never fabricate sensor readings.
15. Never fabricate test results.
16. Never fabricate hardware integration.
17. Never display fake human tracking.
18. Write meaningful automated tests.
19. Run verification after each milestone.
20. Document actual progress and blockers.
21. Preserve existing AI agent configuration.
22. Keep the application offline-capable.
23. Use lightweight visualizations.
24. Ensure all P0 features work before expanding P1 features.
25. Do not claim completion without evidence.

### 29.1 Engineering Approach

Use:

- KISS: Keep It Simple.
- YAGNI: You Aren't Gonna Need It.
- DRY: Don't Repeat Yourself.
- Separation of Concerns.
- Testable implementation.
- Progressive enhancement.

Avoid unnecessary design patterns.

### 29.2 Milestone Execution

For every milestone:

1. Inspect current implementation.
2. Identify requirements.
3. Implement required functionality.
4. Run relevant tests.
5. Fix discovered problems.
6. Verify integration.
7. Update implementation status.
8. Record blockers.
9. Continue to the next milestone when acceptance criteria pass.

### 29.3 Development Status

Use:

- NOT_STARTED
- IN_PROGRESS
- IMPLEMENTED
- TESTED
- BLOCKED
- DEFERRED

Use separate completion indicators for:

- SOFTWARE_VALIDATED
- HARDWARE_VALIDATED
- DEMO_READY

Do not mark HARDWARE_VALIDATED without actual hardware testing.

---

## 30. Definition of Done

WiGuard AI MVP is considered complete when:

### Hardware

- [ ] Arduino UNO Q connected to WiFi.
- [ ] Actual RSSI successfully acquired.
- [ ] Telemetry successfully transmitted.
- [ ] LED Matrix successfully controlled.
- [ ] Device disconnection successfully detected.

### Backend

- [ ] Telemetry validation implemented.
- [ ] Signal processing implemented.
- [ ] Calibration implemented.
- [ ] Motion indicator implemented.
- [ ] Anomaly detection implemented.
- [ ] Fallback detection implemented.
- [ ] Away Mode implemented.
- [ ] Security state machine implemented.
- [ ] REST API implemented.
- [ ] WebSocket implemented.
- [ ] Event storage implemented.

### Frontend

- [ ] Dashboard implemented.
- [ ] Real-time RSSI chart implemented.
- [ ] Sensor metrics implemented.
- [ ] Security status implemented.
- [ ] Calibration controls implemented.
- [ ] Away Mode controls implemented.
- [ ] Security alerts implemented.
- [ ] Device health implemented.
- [ ] Event history implemented.
- [ ] Live data accurately displayed.
- [ ] Simulation data clearly labeled.

### Testing

- [ ] Backend tests pass.
- [ ] Frontend tests pass.
- [ ] Production build passes.
- [ ] Software end-to-end test passes.
- [ ] Hardware end-to-end test passes.
- [ ] Actual detection experiments documented.
- [ ] Known limitations documented.
- [ ] Offline operation verified.

### Documentation

- [ ] README completed.
- [ ] PRD completed.
- [ ] Implementation plan completed.
- [ ] Implementation status updated.
- [ ] Open source attribution documented.
- [ ] Demo instructions available.

### Final Status

MVP_HARDWARE_VALIDATED:

All required hardware, software, and core E2E requirements pass.

MVP_SOFTWARE_ONLY:

Software requirements pass but hardware validation is incomplete.

MVP_PARTIAL:

Some core requirements remain incomplete or blocked.

Only MVP_HARDWARE_VALIDATED may be presented as a successfully
validated hardware sensing prototype.

---

## 31. Elevator Pitch

Every year, many Indonesian families leave their homes during
the mudik season. Although CCTV provides visual monitoring,
there are still areas that cameras cannot observe.

WiGuard AI introduces an additional security layer powered by
Arduino UNO Q and artificial intelligence.

By analyzing changes in WiFi signals, WiGuard AI provides
indications of unusual activity without relying entirely on
cameras.

WiGuard AI does not replace CCTV. It helps address the limitations
of camera-based monitoring.

WiGuard AI.

Beyond the Camera. Beyond the Blind Spot.

---

# END OF PRODUCT REQUIREMENTS DOCUMENT
