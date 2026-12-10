# AGENTS.md — ECE Balloon Bot

Capstone project (ECE 490, Group 13): autonomous weather balloon payload + ground station.

## Architecture (post-CDR; authoritative source is the Assignment 6 revised design report)

- **Flight payload (ESP32-WROOM-32):** MS5611 (pressure), SHT45 (humidity), LSM6DSO32 (IMU), PT103J2 (temperature), SAM-M10Q (GNSS) → filtering, event detection, adaptive sampling → microSD logging + LoRa (LAMBDA62C-9S, 915 MHz).
- **Post-CDR backup sensing:** a second SHT45 and MS5611 on a second I²C bus; these, plus the PT103J2, sit **outside the insulated enclosure** so internal electronics heat does not skew readings.
- **Power (separate PCB):** 1S Li-ion → fuse (moved directly after the battery post-CDR) → DW01 + FET protection → LTC3440 buck-boost (3.3 V) → STC3100 battery monitor + shunt over I²C.
- **Ground station (ESP32-S3):** LoRa RX → USB serial NDJSON → laptop Python ingestion/processing → **web dashboard** (`src/ground_station/dashboard/`).
- Operating modes are set autonomously by the ESP32-WROOM-32 payload: sensing logged at 1 Hz in all modes; TX interval per mode: Normal (10 s), Event (1 s), Low Power (20 s). The dashboard is for monitoring, analysis and logging only — it does not control the balloon.

**Layout note:** the post-CDR design is an ESP32-WROOM-32 payload with an ESP32-S3
 ground receiver (no STM32 on either end; the STM32WL55JC boards were prototyping-only
 bench equipment). The current firmware layout uses an ESP32 payload project
(`src/firmware/payload/esp32/`) with sensor integration. The academic report
(`docs/reports/project-report.md`, Oct 2026) still documents the pre-CDR
STM32-payload split and is superseded by the Assignment 6 revised design
report — the receiver firmware is not started.

## Key directories

- `src/firmware/payload/esp32/` — ESP-IDF payload firmware (sensors, GPS; host tests in `tests/firmware/payload/`)
- `src/firmware/receiver/stm32/` — receiver firmware directory (empty; not started; directory name is historical — the receiver is an ESP32-S3)
- `src/ground_station/server/` — Python telemetry ingestion (implemented non-hardware stages; physical integration outstanding; implementation docs in `docs/implementation/`)
- `src/ground_station/dashboard/` — web dashboard (vanilla HTML/CSS/JS, no build step)
- `experiments/stm32wl-lora-bench/` — LoRa-only bench firmware (STM32WL)
- `archive/stm32wl-lora-trial/` — decommissioned LoRa bench trial (historical reference)
- `docs/datasheets/`, `docs/requirements/` — component documentation
- `docs/architecture/`, `docs/protocols/`, `docs/reports/`, `docs/implementation/` — project docs
- `docs/reports/project-report.md` — pre-CDR academic report (superseded by Assignment 6); `README.md` is the developer entry point

## Project status (per Assignment 6, Dec 2026)

- Main + power-management PCBs designed in Altium (uploaded to Altium Workspace, Dec 9, 2026); power PCB passes design-rule checks. PCBs are not yet committed to `hardware/`.
- Software/firmware prototyping complete; ground server + dashboard validated on simulated telemetry. Receiver firmware and physical hardware integration outstanding (awaiting component delivery).
- Schedule: first test flight target **Feb 27, 2027**; final flight **Apr 1, 2027**; budget CAD $500 (helium/flight costs confirmed with client).
- Constraints: payload ≤500 g within 20×20×20 cm; ≥3 h operation; altitude 10–12 km (ambient −50…−60 °C, ~18–19 kPa); test flights 30–100 m.

## Dashboard constraints (from `src/ground_station/dashboard/plan.md`)

- Dark mission-control theme, laptop 1920×1080, seven pages: Overview, GPS Tracking, Atmospheric Data, Event Analysis, Communication, Data Logs, Settings.
- Real-time updates as packets arrive (no page refresh); stale data greyed out with time-since-last-packet.
- Must work offline in the field: **no CDN dependencies, no tile servers, no npm/build tooling**.
- Monospaced numerals for telemetry/timestamps; cyan/blue accent; green/amber/red status colors.
- Humidity is internal/enclosure humidity (SHT45 not rated for −60 °C ambient) — label it as such.

## Commands

- Dashboard: serve `src/ground_station/dashboard/` over HTTP (e.g. `python3 -m http.server 8000` from that directory) and open in a browser. No build step.
- Tests: see `CONTRIBUTING.md` for the server / dashboard / firmware test commands.

## Conventions

- Vanilla JS, ES modules, no frameworks, no package manager.
- Keep files small and purpose-named.
