# M1.1 — Architecture Freeze & Planning Report

> **Project**: WiGuard AI  
> **Phase**: M1.1 — Architecture Freeze & Rapid MVP Implementation Plan  
> **Status**: `M1_1_ARCHITECTURE_FROZEN_READY_FOR_IMPLEMENTATION`  
> **Date**: 2026-11-28

## 1. Ringkasan Keputusan & Koreksi Teknis
1. **3-Source Architecture (P0)**: Membekukan arsitektur sumber data tunggal (`SIMULATION`, `LAPTOP_LIVE`, `ARDUINO_LIVE`) melalui satu kontrak telemetri terpadu dan satu pipeline deteksi bersama, dengan isolasi kalibrasi per `(source, device_id, radio_link_id)` dan larangan *silent fallback* ke simulasi.
2. **Repeated RSSI & Kalibrasi**: Memastikan nilai RSSI identik berulang pada poll yang berhasil tidak dibuang sebagai *stale data*, serta menetapkan kalibrasi adaptif (`60–120s`, min `100` sampel valid) dengan opsi `quick_demo` berlabel eksplisit.
3. **Detection Engine**: Memprioritaskan *Robust Adaptive Statistical Threshold* sebagai fondasi utama yang andal, dilengkapi `IsolationForest` (`scikit-learn`) jika feature windows memadai dan baseline tidak zero-variance.
4. **Minimal Architecture**: Satu proses FastAPI (`9` modul datar + `sqlite3` stdlib), satu React SPA (2D RF Observatory terlebih dahulu, 3D Three.js sebagai P1 opsional), dan modul UNO Q minimal (`app.yaml`, `python/main.py`, `sketch.ino`).
5. **Verifikasi Environment Tambahan**: `uv 0.13.10` terverifikasi ada di `C:\Users\M-SI\.local\bin\uv.exe`; `Arduino IDE` terpasang di `C:\Program Files\Arduino IDE`, sedangkan **Arduino App Lab** belum terdeteksi di mesin ini.

## 2. File yang Diperbarui / Dibuat
- [prd.md](file:///d:/Kuliah/LOMBA/hackaton%20HLM/docs/mvp/prd.md) — Pembaruan terarah untuk *Laptop-First*, 3-source contract, prioritas P0/P1/P2, kalibrasi adaptif, repeated measurements, dan `wifi_reader.py`.
- [AGENTS.md](file:///d:/Kuliah/LOMBA/hackaton%20HLM/AGENTS.md) — Instruksi proyek, aturan integritas data, skills relevan, dan perintah verifikasi.
- [IMPLEMENTATION_PLAN.md](file:///d:/Kuliah/LOMBA/hackaton%20HLM/docs/IMPLEMENTATION_PLAN.md) — Kontrak API final, state machine + matriks transisi, kontrak AI/testing, dan rencana eksekusi M2–M8 (290 menit).
- [IMPLEMENTATION_STATUS.md](file:///d:/Kuliah/LOMBA/hackaton%20HLM/docs/IMPLEMENTATION_STATUS.md) — Pelacak status milestone (`M0–M1.1` selesai, `M2–M6` `NOT_STARTED`, `M7–M8` `BLOCKED`).
- [README.md](file:///d:/Kuliah/LOMBA/hackaton%20HLM/README.md) — Mengganti nama lama *CareSense-AI* menjadi WiGuard AI dengan status proyek yang jujur.
- [M1_1_ARCHITECTURE_FREEZE_REPORT.md](file:///d:/Kuliah/LOMBA/hackaton%20HLM/docs/output/M1_1_ARCHITECTURE_FREEZE_REPORT.md) — Laporan penyelesaian M1.1 ini.

## 3. Blocker yang Masih Ada
- **Hardware Arduino UNO Q**: Unit fisik dan Arduino App Lab belum tersedia (`BLOCKED_HARDWARE_UNAVAILABLE`), sehingga M7–M8 tetap tertahan hingga hardware tiba.
- **Offline Runtime Verification**: Dependensi lokal sudah lengkap, tetapi eksekusi runtime tanpa internet (termasuk hotspot lokal UNO Q) baru dapat diverifikasi penuh pada M6/M8.

## 4. Kesiapan Implementasi
Seluruh kontrak arsitektur, API, state machine, dan rencana eksekusi M2–M8 telah dibekukan tanpa menulis kode produk apa pun. Proyek siap memulai **M2 — Laptop WiFi Collector & Simulation** setelah otorisasi dari Product Owner.
