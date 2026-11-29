# Contributing

## Branches

- Feature work: `feature/<name>`. Refactors: `refactor/<name>`.
- `main` is the integration branch; work happens on feature/refactor branches.

## Before you merge

- Run the relevant suites:
  - Server: `python3 -m unittest tests.ground_station.server.<module> -v` (from repo root)
  - Integration: `python3 -m unittest tests.integration.test_e2e -v` (from repo root)
  - Dashboard: `node tests/ground_station/dashboard/<test>.test.mjs` (from repo root)
  - Firmware host tests: `tests/firmware/payload/run_*_host_test.sh` (from repo root)
- Keep files small and purpose-named; no framework or npm tooling on the
  dashboard (offline, no build step).

## Workflow

- One stage per branch, tested before review.
- No commit or push without explicit approval.
