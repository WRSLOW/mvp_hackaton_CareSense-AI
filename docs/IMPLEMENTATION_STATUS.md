# WiGuard AI — Implementation Status

**Last Updated**: 2026-11-28  
**Current Phase**: M2–M6 Completed (`M2_M6_LAPTOP_MVP_READY` | `HUMAN_MOTION_VALIDATION_PENDING` | `ARDUINO_HARDWARE_VALIDATION_DEFERRED`)

| Milestone | Scope | Status | Validation Level | Notes |
|---|---|---|---|---|
| **M0** | Environment Preparation | `TESTED` | `VERIFIED_LOCAL` | Python 3.12 `.venv`, Node 24, `uv`, reference repos siap. |
| **M1.0** | Project Discovery & Audit | `TESTED` | `VERIFIED_LOCAL` | Laporan di [M1_0_PROJECT_DISCOVERY_REPORT.md](file:///d:/Kuliah/LOMBA/hackaton%20HLM/docs/output/M1_0_PROJECT_DISCOVERY_REPORT.md). |
| **M1.1** | Architecture Freeze & Plan | `TESTED` | `DOCUMENTED` | Kontrak API, state machine, dan rencana eksekusi dibekukan. |
| **M2** | Laptop WiFi Collector & Simulation | `TESTED` | `SOFTWARE_VALIDATED` | `wifi_reader.py`, `simulator.py`, `sensing.py` + 6 unit tests lulus. |
| **M3** | Signal Processing, Calibration & AI | `TESTED` | `SOFTWARE_VALIDATED` | `detector.py` (statistical + Isolation Forest) + 4 unit tests lulus. |
| **M4** | FastAPI Backend & Security Engine | `TESTED` | `SOFTWARE_VALIDATED` | `main.py`, `security.py`, `storage.py` + 3 tests + `ruff` + `mypy` lulus. |
| **M5** | Frontend Security Dashboard | `TESTED` | `SOFTWARE_VALIDATED` | React + Tailwind + Recharts + 2D/3D Observatory + 4 Vitest + `build`/`eslint` lulus. |
| **M6** | Software E2E & Laptop Live Check | `TESTED` | `SOFTWARE_VALIDATED` | Playwright E2E (1/1 passed) + `LAPTOP_LIVE` aktif (~2.25 Hz). Uji gerak manusia manual masih pending. |
| **M7** | Arduino UNO Q Integration | `BLOCKED` | `ARDUINO_HARDWARE_VALIDATION_DEFERRED` | Ditunda sesuai instruksi; board fisik & App Lab belum tersedia. |
| **M8** | Hardware Validation & Demo | `BLOCKED` | `ARDUINO_HARDWARE_VALIDATION_DEFERRED` | Menunggu M7 & eksperimen gerak berlabel. |
