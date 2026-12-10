# Changelog

All notable changes to this project are documented in this file.
This project uses a simple chronological log — there is no release scheme yet.

## Unreleased

December documentation updates (uncommitted):

- Docs updated to the Assignment 6 revised design report (authoritative):
  README/AGENTS now carry post-CDR backup sensing (second SHT45 + MS5611 on a
  second I²C bus, external to the insulated enclosure), the power chain
  (fuse → DW01 → LTC3440 → STC3100), PCB status (both designed in Altium,
  power PCB passes DRC), and the ECE 491 schedule (test flight Feb 27, final
  flight Apr 1, 2027; CAD $500 budget).
- `docs/requirements/README.md` status note corrected: BMP390 and the heated
  −15…−20 °C setpoint are research-stage proposals, not the final design.
- `docs/reports/component-selection-research.md` and
  `docs/reports/web-viability-research.md` added (new, untracked).
- `src/firmware/payload/esp32/README.md` notes that bench drivers (BME68x,
  MPU-6500) stand in for the final-design sensors awaiting delivery.
- `docs/reports/project-report.md` marked superseded (pre-CDR record).
- `docs/reports/component-selection-research.md` given a status note.
- Earlier same-week edits: STM32-payload references corrected to
  ESP32-WROOM-32 payload / ESP32-S3 ground receiver (README, AGENTS.md,
  docs/requirements, docs/implementation, dashboard plan).

Repo-structure refactor (branch `refactor/repo-structure`):

- Firmware moved into `src/firmware/payload/esp32/` (ESP-IDF project);
  sensor drivers moved into its `components/` directory; host tests moved to
  `tests/firmware/payload/`.
- Ground-station server moved to `src/ground_station/server/`; dashboard to
  `src/ground_station/dashboard/` (vanilla HTML/CSS/JS, no build step);
  test fixtures to `tests/fixtures/`; dashboard and server test suites to
  `tests/ground_station/`; end-to-end test to `tests/integration/`.
- STM32WL LoRa bench firmware moved to `experiments/stm32wl-lora-bench/`;
  decommissioned STM32WL trial to `archive/stm32wl-lora-trial/`.
- Datasheets moved to `docs/datasheets/`; component-selection documentation to
  `docs/requirements/`; server implementation docs to `docs/implementation/`.
- Root `README.md` replaced by a developer entry point; the academic project
  report moved to `docs/reports/project-report.md`.
- New top-level files: `.editorconfig`, `.gitattributes`, `CHANGELOG.md`,
  `CONTRIBUTING.md`, `.github/workflows/ci.yml`.

See `README.md` and `AGENTS.md` for project documentation.
