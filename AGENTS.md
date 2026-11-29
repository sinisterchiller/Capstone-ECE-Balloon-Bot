# AGENTS.md — ECE Balloon Bot

Capstone project (ECE 490, Group 13): autonomous weather balloon payload + ground station.

## Architecture (confirmed in docs/reports/project-report.md)

- **Flight payload (STM32):** MS5611 (pressure), SHT45 (humidity), LSM6DSO32 (IMU), PT103J2 (temperature), SAM-M10Q (GNSS) → filtering, event detection, adaptive sampling → microSD logging + LoRa (LAMBDA62C-9S, 915 MHz).
- **Ground station (ESP32-S3):** LoRa RX → laptop Python ingestion/processing → **web dashboard** (`src/ground_station/dashboard/`).
- Operating modes are set autonomously by the STM32: Normal (5 s sampling), Event (1 s), Low Power (20 s). The dashboard is for monitoring, analysis and logging only — it does not control the balloon.

**Layout note:** the current firmware layout uses an ESP32 payload project
(`src/firmware/payload/esp32/`) with sensor integration, while the academic
report documents an STM32 payload with ESP32-S3 ground receiver. This is a
known gap between the report and the current implementation — do not assume
the report's STM32/ESP32 split is fully realized.

## Key directories

- `src/firmware/payload/esp32/` — ESP-IDF payload firmware (sensors, GPS; host tests in `tests/firmware/payload/`)
- `src/firmware/receiver/stm32/` — receiver firmware directory (empty; not started)
- `src/ground_station/server/` — Python telemetry ingestion (implemented non-hardware stages; physical integration outstanding; implementation docs in `docs/implementation/`)
- `src/ground_station/dashboard/` — web dashboard (vanilla HTML/CSS/JS, no build step)
- `experiments/stm32wl-lora-bench/` — LoRa-only bench firmware (STM32WL)
- `archive/stm32wl-lora-trial/` — decommissioned LoRa bench trial (historical reference)
- `docs/datasheets/`, `docs/requirements/` — component documentation
- `docs/architecture/`, `docs/protocols/`, `docs/reports/`, `docs/implementation/` — project docs
- `docs/reports/project-report.md` — full academic project report (requirements, constraints, trade-offs); `README.md` is the developer entry point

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
