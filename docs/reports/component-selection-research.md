# Component-Level Web Research — Verified Against Primary Sources

> **Status note (Dec 2026):** research-stage input only. The final design per the
> Assignment 6 revised design report does **not** include the BMP390 — pressure is
> MS5611, with backup SHT45 + MS5611 on a second I²C bus post-CDR — and the final
> enclosure is an **insulated** enclosure with external sensors (no confirmed heated
> setpoint). Where this document and Assignment 6 disagree, Assignment 6 wins.

Date: Dec 2026 · Method: Every finding below was read from the **actual source page/datasheet** (manufacturer pages, regulation PDFs, vendor FAQs, community threads) — not from search-engine summaries. Sources listed at the end with what each one proved.
Context: flight to ~10 km → ambient ≈ **−50…−60 °C**, pressure ≈ **26 kPa (260 mbar)**. Planned mitigation: electronics in a **heated enclosure at ≈ −30 °C**; only the external thermistor sees true ambient.

## Summary table

| # | Component | Verdict | Verified key fact | Source |
|---|---|---|---|---|
| 1 | LAMBDA62C-9S (SX1262) | ✅ Keep — 3 action items | −40…+85 °C; **32 MHz XTAL (not TCXO)**; FCC modular approval is **tied to a specific antenna**; known REV2/REV3 init traps | RF Solutions datasheet, RadioLib #153 |
| 2 | Abracon AEACAQ190012-S915 | ⚠️ Bench only; dipole for flight | 190 mm, 3.5 dBi, −40…+85 °C, **bandwidth only 915 ±8 MHz** | Abracon datasheet |
| 3 | SHT45 | ✅ Keep — audit contains an error | Sensor rated **−40…+125 °C** with **3-level heater**, "fully functional in condensing environment" — not the "−30 °C" your audit claims | Sensirion product page |
| 4 | SparkFun SAM-M10Q | ✅ Keep | 80 km / 500 m/s / ≤4 g; TTFF ~23–29 s cold, 1 s hot; onboard backup battery | SparkFun hardware guide |
| 5 | LSM6DSO32 | ✅ Keep (cut-first candidate) | ACTIVE, ±32 g, 0.55 mA high-perf mode | ST product page |
| 6 | Adafruit 4682 microSD | ⚠️ Mitigate | Consumer cards 0…−25 °C; cold-sag-during-erase and brownout FAT corruption are documented HAB failure modes | r/embedded, HAB PCB feedback threads |
| 7 | PT103J2 | ✅ Keep | −80 °C, ±0.2 °C; thermistor = radiosonde industry standard; real error is solar radiation, not the sensor | Littelfuse (local datasheet) |
| 8 | MIKROE-4903 / MS5611 | ✅ Proto; BMP390 for PCB | BMP390: 2-year field data, **0.03 hPa relative / ±0.5 hPa absolute**, 0.16 hPa long-term stability | meteodrenthe 2-yr log; Bosch via Adafruit |
| — | STC3100 / MAX17048 | Either works | MAX17048: ModelGauge **does** compensate temperature/load (correcting earlier claim); no sense resistor; 3 µA hibernate | ADI product page |

---

## 1. LAMBDA62C-9S — LoRa transceiver

**From the RF Solutions datasheet (same doc RS-Online/DigiKey host; also in `docs/datasheets/`):**
- Operating temperature **−40…+85 °C**, storage −55…+115 °C, supply 2.2–3.7 V (900 MHz band section).
- **"A 32MHz crystal oscillator drives the Semtech SX1262"** — it is an XTAL part, not TCXO. Frequency accuracy over temperature is therefore crystal-limited. Inside a regulated −30 °C box this is fine; if the heater fails and the box hits −40 °C, expect drift. → heater interlock matters.
- **FCC modular approval is conditional:** "In order to comply with the Modular FCC certification … an approved antenna must be used which is type **FLEXI-SMARP-918** (Antenna Flexi 1/4 …), antenna gain 2 dBi." Your Abracon whip is definitively **not** the approved antenna, and no ISED (IC) certification appears anywhere in the datasheet or distributor listings.

**From RadioLib issue #153 (the-drums, real bench debugging of LAMBDA62C):**
- `SetDIO3AsTCXOCtrl` **hangs calibration** (BUSY stuck high) because DIO3 is not internally connected — do not use it.
- **REV2 modules have DIO2 not connected to the RF switch** → `SetDIO2AsRfSwitchCtrl` must NOT be used on REV2; REV3 (LAMBDA62-3 datasheet) shows DIO2 connected. You must know which revision you bought before writing the driver.
- No TX_ENABLE/RX_ENABLE pin support like HF modules; RX-high/TX-low convention per datasheet.

**Actions:** (1) confirm ISED certification or swap module; (2) note module revision in the BOM; (3) keep TX channels inside the antenna's 907–923 MHz window (see §2); (4) heater interlock.

## 2. Abracon AEACAQ190012-S915 — antenna

**From the Abracon datasheet (fetched from abracon.com):**
- 190 × Ø12.9 mm whip, **3.5 dBi peak, VSWR ≤2.5, linear pol, 10 W, −40…+85 °C**.
- **Bandwidth: CF ±8 MHz → 907–923 MHz only.** The full Canadian ISM band is 902–928; your LoRa channel plan must stay inside 907–923 MHz or you'll be operating off the antenna's tuned band (and off the module's approved configuration).
- Fit problem stands: 190 mm element in a ~200 mm box.

**Flight alternative (community practice):** wire dipole ~16–17 cm slung below the payload — free, downward torus pattern toward the ground station, no enclosure/fit/approval issues. Keep the Abracon for bench and carrier-board bring-up.

## 3. SHT45 — humidity / local temperature

**From the Sensirion product page (verified directly):**
- **Operating temperature −40…+125 °C**, typical temp accuracy ±0.1 °C, RH ±1 % class, average supply current 0.4 µA, 1.5×1.5×0.5 mm DFN.
- Datasheet family docs confirm a **variable-power heater (three levels)** and "**fully functional in condensing environment**".
- **Correction to your Selection Audit:** the audit says the SHT45 "tolerates −30 °C electronics temperatures" and is "not rated for direct −60 °C ambient." The **sensor die is rated to −40 °C** and has a heater; the −30 °C figure appears to describe the Adafruit breakout's other components, not the SHT45. The audit's conclusion (don't expose it to true −60 °C ambient) still holds with only 20 °C of margin instead of 30 — but the rationale should be corrected.
- **Correction to my earlier report:** I implied the SHT85 was the only Sensirion option with a heater. The SHT45 has one too. SHT85's remaining advantage is its probe/connector form factor for remote sensing.

## 4. SparkFun SAM-M10Q — GNSS

**From the SparkFun hardware guide (verified directly):**
- "Max altitude of **80,000 m**, max velocity of **500 m/s**, acceleration limit **≤ 4 g**" — 10 km is a non-event.
- TTFF: **~23 s cold start** (multi-GNSS), **1 s hot start** thanks to the onboard **3 V/1 mAh backup battery** — which has its own temperature limit (your audit's caution is legitimate for that little cell, not the chip).
- Sensitivity −165 dBm tracking / −158 dBm reacquisition; up to 18 Hz update single-constellation, 5–10 Hz multi.
- Config actions unchanged: **airborne <1 g dynamic model** via UBX at init; antenna sees sky through non-metallic lid; keep module in the heated volume.
- For the flight PCB: bare **MAX-M10S/SAM-M10Q module** — same chip, fraction of breakout cost/size.

## 5. LSM6DSO32 — IMU

**From the ST product page (verified directly):** ACTIVE status, 6-axis SiP, **±4/8/16/32 g** accelerometer, ±125…±2000 dps gyro, **0.55 mA in high-performance mode**, 9 KB batching. Datasheet family: −40…+85 °C (TR variant −40…+105 °C).
- No better alternative needed; ISM330 adds ML cores you won't use. First candidate to **cut** if mass/power tightens — community trackers fly without IMUs.
- Its best job for you: **burst/landing shock detection** (±32 g range is genuinely useful) and swing damping.

## 6. Adafruit 4682 microSD — storage

**From r/embedded and HAB PCB-feedback threads (visited):** documented stratosphere failure modes — consumer cards rated only **0…−25 °C**; cold battery sag during high-current erase cycles (50–100 mA) resets the card mid-write; FAT32 allocation caches corrupt the whole log on brownout; spring sockets lose contact under thermal contraction.
- Inside your −30 °C heated box a consumer card is *probably* fine **if** power is clean — but the plan should be: industrial −40 °C-rated card, append-only flushed logging (no cached FAT state), bulk capacitance at the card's VCC. FRAM (MB85RS-class) for the critical event log if you want belt-and-braces.

## 7. PT103J2 — external air temperature

- Littelfuse datasheet (local): −80 °C floor, ±0.2 °C interchangeability — inside your ±1.0 °C requirement with margin. Thermistors are what operational radiosondes use for upper-air temperature; this is the right instrument class.
- The dominant real-world error is **solar radiation error** (several °C in daylight at altitude), not sensor temp range. Mitigations: reflective shield / boom mount away from the warm box, low excitation current (self-heating), or a radiation-correction term. Worth a paragraph in the report.
- TMP117 (±0.1 °C, −55…+150 °C, digital) is a viable simpler-interface alternative but slower; no reason to switch.

## 8. MS5611 vs BMP390 — pressure

**MS5611 (local datasheet):** 10–1200 mbar, −40…+85 °C → 25× margin over your 10–110 kPa requirement at 10 km.

**BMP390 — from a 2-year continuous field comparison (meteodrenthe.nl, visited):**
- "These are superb devices… deviation [between BMP388 and BMP390] rarely exceeds 0.05 hPa" over 2 years of continuous operation.
- Datasheet figures the author confirms in the field: **relative accuracy 0.03 hPa, absolute ±0.5 hPa, long-term stability 0.16 hPa**; a one-time offset calibration handles absolute error.
- For your ±0.5 % requirement: at 10 km (260 mbar), ±0.5 hPa absolute is ±0.19 % — spec met with margin; relative accuracy is what matters for the vertical profile, and BMP390's 0.03 hPa is ~10× better than needed.
- **Verdict:** keep MS5611 (MIKROE breakout) for prototype; move to **bare BMP390 LGA (~$5)** on the flight PCB — better noise, smaller, cheaper than the $20 MikroE board. BMP581 (±1.2 Pa relative) if you want the best profile resolution.

## Power chain & battery

- **MAX17048/49 (ADI page, verified):** ModelGauge **"Compensates for Temperature/Load Variation"** — my earlier "no temperature compensation" claim was wrong; corrected. No current-sense resistor, 3 µA hibernate / 23 µA active, ±7.5 mV/cell voltage measurement, Linux driver available. The **STC3100** (your CDR pick) is a phone-grade fuel gauge with temperature sensing — both work; MAX17048 is cheaper and has an ESP-IDF driver, which matters since the payload MCU is ESP32. Either way, also read a **battery thermistor** for heater control and treat cold SOC estimates with suspicion.
- **LTC3440 buck-boost:** −40…+125 °C, auto-PFM — keep. **EVVO-DW01** protection: keep, add the SQRA's fuse.
- **Battery alternative worth considering (High Altitude Science FAQ, visited):** for cold, HAS — a major HAB vendor — says *"In most cases insulation is not necessary… the best solution is to only use batteries rated for cold temperatures"* and recommends **Energizer Ultimate Lithium (Li-FeS2)** cells for flight computers. That's the no-heater path: simpler power budget, no recharge, lower energy density, worse for a heater-assisted design. Your heated-enclosure + LiPo path is the higher-performance option; HAS's FAQ is the citation for the simpler alternative and for the fact that **insulation alone is not a cold strategy**.

## Regulatory — verified from the actual regulation texts

**RSS-247 (ISED, fetched the real PDF) — this is the standard that governs LoRa in 902–928 MHz in Canada:**
- §5.2 DTS: **minimum 6 dB bandwidth 500 kHz**; power spectral density **≤ 8 dBm in any 3 kHz**.
- §5.4(d): **max peak conducted output 1 W; e.i.r.p. ≤ 4 W**.
- Consequences for you:
  - LAMBDA62C at +22 dBm (160 mW) conducted is **far below 1 W** — power is a non-issue.
  - PSD at 22 dBm over 125 kHz ≈ 5.8 dBm/3 kHz; over 500 kHz ≈ −0.2 dBm/3 kHz — **both pass** the 8 dBm/3 kHz limit.
  - ⚠️ **BW125 LoRa does not meet the 500 kHz minimum 6 dB bandwidth** of RSS-247 §5.2(a). Plan channels at **BW500** (or verify your module's ISED certification covers its intended bandwidths). This is a concrete, previously-missed compliance constraint.
- RSS-210 §B (also verified) offers an alternative certification path (50 mV/m @ 3 m field-strength limit) and explicitly cross-references RSS-247 for DTS devices — RSS-247 is your path.
- **r/Lora Canada thread (visited):** 902–928 MHz is **ISM-primary** in Canada (amateur is secondary); "to operate as ISM licence-exempt, you need licence-exempt equipment" — i.e., **ISED-certified**. The LAMBDA62C shows no IC ID → certification gap confirmed from three directions (datasheet, distributor, community).

**CAR 602.42 (verified verbatim via Stratoflights, a vendor that launches in Canada):**
- "No person shall release an unoccupied free balloon having a gas-carrying capacity of more than **115 cubic feet (3.256 m³)** except in accordance with an authorization issued by the Minister pursuant to section 602.44."
- **Key detail from the vendor's procedure: the measured quantity is the balloon's gas-carrying capacity at sea level**, not burst volume. A 1200 g latex balloon (~1.5 m dia at sea level → ~1.8 m³) is **under** the threshold; even a 3000 g balloon (~3.0 m³) stays under. Your earlier worry about the threshold is largely resolved — but document the sea-level volume of your chosen balloon in the launch checklist.
- **High Altitude Science FAQ (visited):** for Canadian launches, coordinate with **Transport Canada and NAV CANADA** before flight (NOTAM-equivalent process) — confirmed as standard practice, not optional.

## Flight profile facts (vendor-verified)

- High Altitude Science FAQ: "Flights typically last **two to three hours**" — confirms the 3 h endurance requirement is at the edge; 4–5 h with heater margin remains the recommendation.
- Ascent ~5 m/s, burst ~25–30 km, descent 30–60 min — unchanged.

## Corrections made in this pass (vs. the previous draft)

1. **SHT45:** rated −40…+125 °C with a 3-level heater and condensing-operation support — the audit's "−30 °C" figure and my "SHT85 is the heated option" claim were both wrong/imprecise.
2. **MAX17048:** ModelGauge *does* compensate temperature/load — earlier "no temp compensation" claim retracted.
3. **RSS-210 Annex F** is for field-disturbance sensors, **not** LoRa; the governing standard is **RSS-247**, whose 500 kHz minimum bandwidth rule is a new, concrete constraint (use BW500).
4. **Balloon volume threshold** applies at **sea-level gas capacity** — typical HAB balloons are exempt; document, don't panic.
5. **LAMBDA62 FCC approval** is tied to the FLEXI-SMARP-918 antenna specifically — strengthens the "get an ISED-certified module" recommendation.

## Sources visited (primary)

| Source | What it proved |
|---|---|
| RF Solutions LAMBDA62 datasheet (local copy = RS/DigiKey doc) | −40…+85 °C; 32 MHz XTAL; FCC approval tied to FLEXI-SMARP-918 antenna |
| RadioLib GitHub issue #153 | REV2 DIO2/DIO3 init traps; no TCXO control line |
| Abracon AEACAQ190012-S915 datasheet (abracon.com) | 3.5 dBi; 907–923 MHz bandwidth; −40…+85 °C |
| Sensirion SHT45 product page | −40…+125 °C; heater; 0.4 µA; ±0.1 °C |
| SparkFun SAM-M10Q hardware guide | 80 km/500 m/s/≤4 g; TTFF; backup battery |
| ST LSM6DSO32 product page | ACTIVE; ±32 g; 0.55 mA |
| meteodrenthe.nl BMP388/390 2-year log | 0.03 hPa rel / ±0.5 hPa abs field-confirmed |
| ADI MAX17048 product page | ModelGauge temp/load compensation; 3 µA |
| ISED RSS-247 Issue 2 PDF (ised-isde.canada.ca) | 500 kHz min 6 dB BW; 8 dBm/3 kHz PSD; 1 W / 4 W e.i.r.p. |
| ISED RSS-210 Issue 11 PDF | §B alternative path; Annex F = FDS only |
| Stratoflights Canada tutorial | CAR 602.42 verbatim; sea-level volume criterion |
| r/Lora "915MHz band in Canada" thread | ISM-primary; certified equipment required |
| High Altitude Science FAQ | 2–3 h flights; TC + NAV CANADA coordination; Energizer Ultimate Lithium cold-battery alternative |
| r/embedded + HAB PCB threads | microSD cold/brownout failure modes |

**Not fetched (noted):** NASA NTRS Chin 2016 paper (site timed out; cited from search metadata only), Dave Akerman's site (restructured, article URLs not recoverable).

---

# Deep-Dive Addendum (second research wave)

Every item below was read from the primary source named. Corrections to the first draft are marked.

## A. Commercial benchmark — Vaisala RS41-SGP (their report's own reference [2])

Fetched the actual RS41-SGP datasheet PDF (B211444EN-J) from Vaisala's docs portal. Side-by-side with the team's requirements:

| Quantity | RS41-SGP (commercial) | Team requirement | Team part | Gap |
|---|---|---|---|---|
| Temperature sensor | **Platinum resistor (RTD)**, +60…−95 °C, 0.01 °C res, 0.5 s response | ±1.0 °C | PT103J2 **NTC thermistor** | Team spec is ~3× looser; RS41 uses an RTD, not a thermistor |
| Temp uncertainty | 0.2 °C ground / **0.3 °C <16 km** / 0.4 °C >16 km | ±1.0 °C | — | Comfortable |
| Humidity | Thin-film cap, 0–100 %RH, 2 %RH, **valid only T > −60 °C** | ±5 % | SHT45 | Team spec looser; **RS41 has the identical −60 °C humidity validity limit** → validates deprioritizing high-altitude RH |
| Pressure | Silicon cap, surface → **3 hPa** (≈48 km), 0.01 hPa res | ±0.5 % | MS5611 (10–1200 mbar) | MS5611 covers 12 km (≈190 mbar) with margin |
| GNSS | GPS/Galileo/BeiDou, ≥48 ch, 35 s cold / 1 s hot | 1 Hz logging | SAM-M10Q | Comparable |
| Telemetry | 400 MHz GFSK 4800 bps, **up to 350 km**, ≥60 mW | 95 % delivery | LoRa 915 MHz | Team link has far more margin (see §C) |
| Mass | **84 g total** (whole radiosonde) | <500 g payload | — | Team budget is ~6× the entire commercial sonde |

**Takeaways:** (1) every team spec is looser than the commercial gold standard — appropriate for a student build; (2) the professional temperature sensor is a **platinum RTD**, so the team's NTC thermistor is a deliberate cost/speed trade, not an oversight; (3) Vaisala caps humidity validity at −60 °C for the same physical reason the team flagged for the SHT45 — strong external validation.

## B. Standard atmosphere at target altitude (computed from US Std Atmosphere 1976, troposphere lapse 6.5 K/km)

| Altitude | Temp | Pressure |
|---|---|---|
| 10 km | −50.0 °C | 26.4 kPa (198 mbar) |
| 11 km (tropopause) | −56.5 °C | 22.6 kPa (170 mbar) |
| 12 km | **−56.5 °C** (isothermal above 11 km) | ~19.3 kPa (145 mbar) |

Confirms the team's −60 °C design point and that the MS5611's 10–1200 mbar range covers 12 km with >7× margin. (Note: above 11 km temperature is constant at −56.5 °C, not falling further.)

## C. LoRa link budget — range claim quantitatively verified

Computed FSPL + link budget for the LAMBDA62 (+22 dBm, SX1262 sensitivity ~−122 dBm @ BW500/SF8):

| Config | 10 km | 50 km | 100 km | 200 km |
|---|---|---|---|---|
| Abracon 3.5 dBi both ends | **+37 dB** | +23 dB | +17 dB | +11 dB |
| Wire dipole 2 dBi both ends | **+33 dB** | +19 dB | +13 dB | +7 dB |
| Ground Yagi 9 dBi | **+43 dB** | +29 dB | +23 dB | +17 dB |

**The link closes with 30+ dB margin at 10 km and is still positive at 200 km with a plain dipole.** This independently confirms the community's 150–800 km range reports. RF risk is therefore **antenna orientation/polarization and near-field detuning, not link budget** — don't over-invest in RF; do mount the antenna correctly.

**SX1262 XTAL drift — resolved as a non-issue:** a 32 MHz crystal at ±30 ppm over temperature = ±27 kHz at 915 MHz. LoRa tolerates ~±25 % of channel bandwidth (±125 kHz at BW500). Since **RSS-247 already mandates BW500**, crystal drift fits with ~5× headroom. The earlier "XTAL drift" concern is downgraded: it only matters if they illegally use BW125.

## D. Endurance requirement — important refinement

Ascent at the standard 5 m/s (Stratoflights/HAS quoted 4–5 m/s):
- **To the 12 km design ceiling: ~40 min ascent + ~35–50 min descent ≈ 80–95 min total flight.**
- To a ~30 km burst: ~100 min ascent + ~50 min descent ≈ 2.5 h.

**Correction to the first draft:** the "2.5–3.5 h flight / raise battery to 4–5 h" advice assumed a 30 km burst. **If the team caps the flight at their stated 12 km design ceiling, total flight is only ~1.3–1.6 h, and the 3 h battery requirement already carries ~2× margin** — enough to run a heater continuously. The endurance question hinges entirely on the chosen flight ceiling: **decide 12 km cap vs. free-rise burst explicitly, then size the battery.** At 12 km, 3 h is generous; at 30 km, it's tight.

## E. Battery cold spec — correction to the "skip the heater" idea

Energizer Ultimate Lithium (Li-FeS2, L91) operating temperature, per two distributor datasheets (RS, Master Instruments): **−40 °C to +60 °C** — *not* −60 °C.
- Inside the team's **heated enclosure (−30 °C)** the L91 is comfortably in spec → viable as the cell.
- The **no-heater / insulation-only** variant (High Altitude Science style) would run the L91 **below its −40 °C rating at 12 km (−56.5 °C)** → reduced/unreliable capacity.
- **Conclusion:** thermal management is needed regardless of chemistry. The heated-enclosure approach is validated; LiFeS2 is not a magic escape from heating at 12 km. (HAS still recommends LiFeS2 because their payload boxes insulate and the cells run at low drain — but that's margin, not a spec guarantee.)

## F. Balloon sizing & CAR 602.42 interpretation — resolved

- Vendor data (Stratoflights/HAS/Scientific Sales): 800 g balloon → ~7.5 m **burst** diameter, ~30 km burst, 4–5 m/s ascent; 1200 g → 34–37 km burst.
- **The regulatory 3.256 m³ threshold is measured at sea-level gas capacity** (Stratoflights' launch procedure: "Volumen auf Meeresspiegelsöhe"), not burst volume. An 800–1200 g balloon at sea-level inflation is ~1–2 m³ → **under the threshold, no individual authorization needed.**
- Action: record the chosen balloon's **sea-level** volume in the launch checklist; still coordinate TC + NAV CANADA (HAS FAQ confirms this is standard for Canadian launches).

## G. Telemetry ecosystem correction

**radiosonde_auto_rx decodes only commercial sonde formats** (RS41, DFM-06/09/17, Meteomodem M10/M20, iMet-4/54, etc.) at 400/1680 MHz — verified from its support matrix. It will **not** decode a generic LoRa DIY payload.
- The correct path for a DIY LoRa payload to reach public tracking is **amateur.sondehub.org** (SondeHub Amateur), the same ingest TBTracker-RX uses (verified from its README: "uploads telemetry data in the correct format to amateur.sondehub.org").
- **Action:** the team's private WebSocket frames are fine for their own dashboard; for community tracking/recovery help they'd add a SondeHub-Amateur-compatible upload (callsign-based), not an auto_rx format.

## H. Cold-PCB protection — a trade, not a freebie

General advice says "conformal-coat the PCB" for condensation. But a HAB practitioner (QRPLabs groups.io) reports that **conformal coating and potting can *increase* SMD solder-joint failures** on long high-altitude flights, because rigid coatings/potting stress joints under thermal cycling. Nuance:
- If coating: use a **flexible** coating (silicone or parylene), not rigid urethane/acrylic, to avoid cracking/strain at −50 °C.
- Their heated enclosure (−30 °C, vented) already limits condensation cycling — coating may be optional. Decide based on whether moisture can reach the board during ascent/descent through cloud.

## Corrections summary (this wave)

1. **radiosonde_auto_rx** ≠ generic-LoRa decoder; DIY LoRa → SondeHub Amateur instead.
2. **Energizer L91 rated −40 °C**, not −60 °C → no-heater variant is out of spec at 12 km; heating needed regardless.
3. **Endurance:** at a 12 km cap the flight is ~1.3–1.6 h, so 3 h battery is ~2× margin; the "raise to 4–5 h" advice only applies to a 30 km free-rise.
4. **SX1262 XTAL drift** is a non-issue at the RSS-247-mandated BW500.
5. **CAR 602.42** threshold = sea-level volume; typical HAB balloons are exempt.
6. **Conformal coating** can hurt solder joints under thermal cycling — use flexible coating or rely on the vented heated box.

## Sources visited (second wave)

| Source | Proved |
|---|---|
| Vaisala RS41-SGP datasheet PDF (B211444EN-J, via docs.vaisala.com API) | Commercial benchmark specs; RTD temp; −60 °C humidity limit; 84 g mass; 350 km range |
| US Standard Atmosphere 1976 model (computed) | 10/11/12 km temp & pressure |
| FSPL/link-budget computation (LAMBDA62 + SX1262 sensitivity) | 30+ dB margin at 10 km; link closes to 200 km |
| Stratoflights / HAS / Scientific Sales balloon listings | 800–1200 g burst dia/alt, 4–5 m/s ascent, sea-level volume criterion |
| RS + Master Instruments L91 datasheets | Energizer Ultimate Lithium −40…+60 °C |
| projecthorus/radiosonde_auto_rx README support matrix | Commercial-sonde-only decoding |
| RoelKroes/TBTracker-RX README | SondeHub Amateur is the DIY-LoRa ingest path |
| QRPLabs groups.io (practitioner report) | Coating/potting can stress SMD joints under thermal cycling |

**Still not fetched:** NASA NTRS Chin 2016 (portal timeout), Dave Akerman articles (site restructure), exact SondeHub-Amateur frame schema (GitHub API rate-limited mid-session).

## I. MS5611 pressure accuracy vs. the team's ±0.5 % spec and −30 °C enclosure — concrete gap

From the team's **own local datasheet** (`docs/datasheets/08_TE_MS5611-01BA03.pdf`):

| MS5611 spec | Value |
|---|---|
| Operating range | 10–1200 mbar, **−40…+85 °C** |
| Accuracy @ 25 °C, 750 mbar | **±1.5 mbar** |
| **Error band, −20…+85 °C, 450–1100 mbar** | **±2.5 mbar** (with autozero at one pressure point) |
| Resolution | 0.065 mbar (OSR 256) … 0.012 mbar (OSR 4096) |
| Temp accuracy | ±0.8 °C |
| Long-term stability | ±1 mbar/yr |

Two concrete problems surface:

1. **The ±0.5 % spec is marginal at 12 km.** At 12 km (~190 mbar), the MS5611's ±2.5 mbar over-temperature error band is **±1.3 % of reading** — *worse* than the team's ±0.5 % requirement. At sea level (750 mbar) ±1.5 mbar = ±0.2 %, fine. So the spec is met low, but **not guaranteed at the flight ceiling** unless they autozero + temperature-compensate. (The BMP390's ±0.5 hPa absolute = ±0.26 % at 190 mbar would meet ±0.5 % — one more reason it's the better flight-PCB part.)
2. **The −30 °C enclosure setpoint is below the MS5611's −20 °C accuracy floor.** The ±2.5 mbar band is only guaranteed **−20…+85 °C**. Their heated-enclosure target of −30 °C sits 10 °C *below* that, where accuracy is unspecified (worse). Either **raise the enclosure setpoint to ≈ −15…−20 °C**, do a low-temperature calibration, or move to a part specified to −40 °C.

**Action:** reconcile the thermal setpoint with sensor accuracy floors — this affects MS5611, SHT45 (−40 °C die but the audit's −30 °C figure), and the GNSS crystal simultaneously. A single ~−15 °C box setpoint would keep every part in its guaranteed band *and* still protect the battery (L91 in-spec to −40 °C).

## J. Refined recommendation set (after both waves)

1. **Thermal setpoint:** raise the heated enclosure from −30 °C to **≈ −15…−20 °C** so the MS5611 (−20 °C accuracy floor), SHT45, and GNSS crystal all stay inside guaranteed specs; battery (L91, −40 °C) and LAMBDA62 (−40 °C) remain fine.
2. **Pressure part:** keep MS5611 for proto **but** plan **BMP390** for the flight PCB — it meets ±0.5 % at 12 km where the MS5611 is marginal, and is smaller/cheaper as a bare LGA.
3. **Pressure calibration:** autozero at launch (sea level) + temp-comp using the sensor's own temperature output; verify against a reference at **low pressure**, not just sea level.
4. **Radio:** confirm ISED certification; use **BW500** channels inside 907–923 MHz (antenna + RSS-247 compliant); note LAMBDA62 module revision (REV2 DIO2 trap).
5. **Endurance:** decide flight ceiling explicitly — 12 km cap ⇒ ~1.3–1.6 h flight ⇒ 3 h battery is ~2× margin (heater affordable); 30 km free-rise ⇒ ~2.5 h ⇒ 3 h is tight.
6. **Battery:** heated enclosure makes LiPo or Li-FeS2 both viable; no-heater is out of spec at 12 km regardless of chemistry.
7. **Balloon:** record sea-level volume (<3.256 m³ ⇒ CAR-exempt); coordinate TC + NAV CANADA.
8. **Tracking:** private WebSocket frames for the dashboard; add a SondeHub-Amateur upload (callsign) if public tracking/recovery help is wanted — *not* a radiosonde_auto_rx format.