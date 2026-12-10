# ESP32 Payload Firmware (Balloon Bot)

ESP32-IDF application for the flight payload: climate sensing (BME68x), MPU-6500
inertial measurement, NMEA parsing + GPS. A local sensing demonstration — not yet
wired into the ground-station pipeline (no telemetry is sent to the ground receiver).
These bench drivers stand in for the final-design sensors (MS5611 pressure,
SHT45 humidity, LSM6DSO32 IMU, PT103J2 temperature, SAM-M10Q GNSS per the
Assignment 6 report), which are awaiting delivery; driver work on the bench
hardware validates the integration path ahead of the final PCBs.

## Layout

- `main/` — application sources: `main.cpp`, `gps.cpp`, `bme.cpp`, `mpu.cpp`
  (plus `gps.h`, `bme.h`, `mpu.h`). `main/CMakeLists.txt` registers
  `main.cpp`, `gps.cpp`, `bme.cpp`, `mpu.cpp` with `REQUIRES nmea_parser bme68x mpu6500`.
- `components/` — vendored drivers: `nmea_parser`, `bme68x`, `mpu6500`,
  `mpu9250` (historical — the active path uses the MPU-6500).
- `CMakeLists.txt`, `sdkconfig.defaults`, `sdkconfig.ci` — ESP-IDF project config.

## Build

Requires ESP-IDF (not available on the host dev machine) — run these commands
from the repository root (exact steps per `GPS-INTEGRATION.md` §4):

```bash
cd src/firmware/payload/esp32
source ~/.espressif/v5.5.2/esp-idf/export.sh
idf.py build
```

## Host-side regression tests

No ESP-IDF, hardware, or Python required — run from the **repository root**:

```bash
tests/firmware/payload/run_bme68x_host_test.sh
tests/firmware/payload/run_mpu6500_host_test.sh
tests/firmware/payload/run_mpu9250_host_test.sh
tests/firmware/payload/run_stm32_uart_host_test.sh
```

## Docs

- `GPS-INTEGRATION.md` — GPS wiring, mutex strategy, validation checklist (all PENDING).
- `components/nmea_parser/README.md` — NMEA parser provenance and usage.
- Component READMEs under `components/` — provenance and host-test pointers.
