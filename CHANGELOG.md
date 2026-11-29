# Changelog

All notable changes to this project are documented in this file.
This project uses a simple chronological log — there is no release scheme yet.

## Unreleased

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
