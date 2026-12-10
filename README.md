# Balloon Bot

Autonomous weather-balloon payload + ground station — ECE 490 Capstone (Group 13).

Two-part system:

- **Flight payload** — ESP32-IDF firmware in `src/firmware/payload/esp32/`
  (sensors, GPS). Host-tested; hardware integration outstanding.
- **Ground station** — Python ingestion server in `src/ground_station/server/`
  (ESP32-S3 serial → validated WebSocket frames) plus an offline vanilla-JS
  dashboard in `src/ground_station/dashboard/` (no build step).

> **Document status:** the academic report (`docs/reports/project-report.md`)
> documents the original STM32-payload / ESP32-ground-station spec. The revised
> (post-CDR) design is an **ESP32-WROOM-32 payload** with an **ESP32-S3 ground
> receiver** — see the Assignment 6 revised design report; the STM32WL55JC boards
> were prototyping-only bench equipment.
>
> **Project status (per Assignment 6, Dec 2026):** both custom PCBs (main +
> power management) are designed in Altium and uploaded to the Altium Workspace;
> the power PCB passes design-rule checks. Software/firmware prototyping is
> complete (sensor acquisition, GNSS, LoRa, ground server + dashboard tested on
> simulated telemetry). Awaiting delivery of the selected components; targets are
> a first test flight by **Feb 27, 2027** and the final flight by **Apr 1, 2027**.

## Repository layout

```
src/firmware/payload/esp32/      ESP-IDF payload firmware (sensors, GPS)
src/firmware/receiver/stm32/     Receiver firmware (not started; ESP32-S3 receiver)
src/ground_station/server/       Python telemetry ingestion (S1–S4 implemented)
src/ground_station/dashboard/    Offline vanilla-JS dashboard
tests/                           Firmware + server + dashboard + integration tests
docs/                            architecture, requirements, protocols, implementation, datasheets, reports
hardware/                        schematics, PCB, bom (designs complete in Altium; files to be committed)
experiments/                     stm32wl-lora-bench (LoRa bench firmware)
archive/                         stm32wl-lora-trial (decommissioned, historical)
scripts/                         helper scripts (placeholder)
```

## Running

- Dashboard: serve `src/ground_station/dashboard/` over HTTP
  (`python3 -m http.server 8000` from that directory) — no build step.
- Server: `cd src/ground_station/server && python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`
  — then `python3 main.py --help` and start it; the dashboard connects to
  `ws://localhost:8765/ws`.
- Tests: see `CONTRIBUTING.md`.

## Contributing

See `CONTRIBUTING.md`.
