# Balloon Bot — Web Research: Viability & Improvement Review

Date: Dec 2026 · Method: Chrome-based web research (Google/HAB community/ISED/Transport Canada/u-blox) cross-checked against local datasheets in `docs/datasheets/` and `docs/reports/project-report.md`.

## Verdict

**The project is viable.** The architecture (sensor cluster → MCU → LoRa telemetry → Python ground station + web dashboard) is essentially the same design used across the mature high-altitude ballooning (HAB) community and commercial radiosondes. Every subsystem choice maps to something flown successfully many times. The real risks are **regulatory compliance (ISED certification + balloon gas volume)**, **cold-weather power**, and a **too-tight endurance requirement** — all fixable at this stage.

---

## 1. Prior art — this design is well-trodden (and your biggest shortcut)

| Project | Relevance |
|---|---|
| **PTHSonde** (github.com/todd-tracerlab/PTHSonde) | Open radiosonde: ESP32 flight side + LoRa + packaged ground station with live map. Closest existing analog to Balloon Bot — study its frame format, power sequencing, and ground software. |
| **TBTracker / TBTracker-RX** (RoelKroes) | The de-facto HAB tracker firmware (RTTY + LoRa), proven over hundreds of flights. |
| **radiosonde_auto_rx** + **SondeHub** | Community receiving network. SondeHub has effectively replaced HabHub for live tracking; it decodes many payload formats. **Improvement:** emitting a format radiosonde_auto_rx already understands gets you free tracking infrastructure + a public track page for recovery. |
| **Dave Akerman's HAB guides** (daveakerman.com) | The community playbook: payload boxes, heater control, antenna practice, launch/recovery logistics. |
| **KHO-radiosonde** (UNISvalbard), **spacebridgehabpcb** (eigenlucy) | Open PCB references for a custom-payload-board approach like your `hardware/` milestone. |
| NASA NTRS — *"Avionics and Power Management for Low-Cost High-Altitude Balloons"* (Chin et al., 2016) | Directly on your problem: cold-soak battery behavior and low-cost avionics power architecture. Cite it. |

Your ESP32-IDF payload + Python ingestion split mirrors PTHSonde almost exactly — good external validation.

## 2. Regulatory findings (biggest non-engineering risk)

- **Balloon size — CAR 602.42/602.44:** unoccupied free balloons with gas capacity **> 115 ft³ (3.256 m³)** need Ministerial authorization. A balloon that lifts a 500 g payload + chute at ~5 m/s is typically a 1200 g latex balloon → burst volume ≈ 3.0–3.6 m³. **You are right at the threshold.** Action: size the lift so burst-volume stays under 3.256 m³, or plan for authorization. Even under the limit, coordinate with **NAV CANADA** and expect a NOTAM if drift approaches controlled airspace (Edmonton is Class C territory).
- **Radio — ISED, not FCC:** your report cites SOR/96-484 correctly, but the LAMBDA62 datasheet only claims **FCC (918 MHz "modular") and CE (868 MHz)** certification — **no ISED (IC) certification visible**. Licence-exempt 902–928 MHz operation in Canada falls under **RSS-210 Annex F / RSS-247** and requires ISED-certified apparatus. Action: verify the LAMBDA62C-9S has an IC ID, or swap to an ISED-certified SX1262/SX1276 module. Note the module is also sold as 868 MHz — make sure you buy the 915/918 variant and pair it with the Abracon 915 antenna you already selected.
- Your report's existing citations (CAR 602.42, CAR 601.24, SOR/96-484) show the right instinct; add NAV CANADA coordination and the ISED-certification check to the design-constraints section.

## 3. RF link — massive margin; the constraint is antenna, not power

- Community data: a **downward-facing omni at 915 MHz achieves 150–700 km** line-of-sight at HAB altitudes; Reddit/HabHub reports of 800 km with basic omnis are common.
- LAMBDA62 (verified in your local datasheet): **+22 dBm TX, −148 dBm RX sensitivity, 170 dB link budget** — the link will not be the limiting factor at all.
- Improvements:
  1. Mount the antenna **pointing down** (dipole vertical under the payload), keep it ≥ a few cm from the battery/PCB/metal — your constraint about conductors near the antenna is exactly right.
  2. Ground station: a modest Yagi or colocated antenna on a tall point beats laptop-whip antennas.
  3. At 12 km the path is nearly LOS — expect near-100% delivery with SF7–SF9; your 95% packet-delivery target is comfortably achievable. Keep SF low during ascent (fast Doppler/short dwell), allow higher SF for recovery beacon.

## 4. GPS — SAM-M10Q is fine, but configure it

- u-blox M10 rated **80 km altitude / 500 m/s** (confirmed on u-blox portal/datasheets) — your 12 km target is far inside limits (the old 18 km / 50 m/s COCOM traps applied to u-blox 6/7/8 generations).
- Improvements: set the **dynamic platform model to airborne <1g** via UBX-CFG-NVGM5 at init (default "portable" filtering can clamp on fast ascent); fuse GNSS altitude with the MS5611 baro for the profile (baro is far more precise vertically); cold-soak the module's crystal — keep it in the insulated/warmed volume.

## 5. Cold, power, and endurance — the real engineering fight

- Your −60 °C constraint is the HAB community's standard worst case, and it's the one spec most likely to kill a flight:
  - **MS5611 rated −40…+85 °C** (confirmed in local datasheet) — matches your report's finding that insulation is required. Same for SHT45 (−40 °C floor).
  - **LiPo/Li-ion cannot discharge meaningfully below 0 °C and must never charge below 0 °C.** Standard HAB solution: an insulated box + **thermostatically controlled heater pad** (thermistor-driven, target ~+10–20 °C internal, a few watts duty-cycled). The NASA NTRS paper and Dave Akerman's guides both converge on this. Your "payload must not contain trapped air" constraint also matters here — vent the enclosure.
  - Pre-warm batteries at the launch site; charge only above 0 °C.
- **Endurance: 3 h is too tight.** Realistic flight: 1.5–2 h ascent (5 m/s to ~25–30 km burst) + 30–60 min parachute descent ≈ **2.5–3.5 h door-to-door**, before you add recovery-beacon time and margin. With a heater stealing watts, a 3-hour budget will brown out near landing — the worst possible moment. **Recommend raising the non-functional requirement to ≥ 4–5 h** including heater duty cycle, or justify 3 h as "ascent + burst only."
- Low Power Mode at 20 s sampling is sensible; consider also cutting LoRa TX power and switching to a recovery-only beacon below threshold.

## 6. Requirements-level observations

| Item | Finding | Suggested change |
|---|---|---|
| 3 h battery @ workload | Below realistic flight time + heater | Raise to 4–5 h incl. heater |
| ±0.5 % pressure | MS5611 gives ±1 mbar abs (~±0.8 % at 1013 mbar, better at altitude); fine, but verify against reference at low pressure, not just sea level | Keep, document test at reduced pressure |
| Humidity at altitude | You already deprioritized SHT45 below −40 °C — correct call; frost/ supersaturation makes upper-troposphere RH mostly meaningless anyway | State explicitly: RH valid below ~−40 °C only |
| IMU (LSM6DSO32) | Useful for swing/spin detection and pendulum damping, not atmosphere | Keep, but it's the first thing to cut if mass/power gets tight |
| Event detection | Novel vs. commercial sondes (they're passive) — this is your differentiator; keep thresholds simple (vertical speed, temp gradient, impact/shock for landing detection) | Landing/tap detection is the most useful "event" for recovery |
| Ground station | Custom WebSocket frames are fine internally, but emitting a radiosonde_auto_rx-compatible frame adds SondeHub tracking for free | Consider a dual-format TX or a converter on the ingestion server |

## 7. Recommended improvement list (ranked)

1. **Verify ISED certification** of the 915 MHz radio module before PCB spin; this is a pass/fail compliance item.
2. **Size balloon burst volume < 3.256 m³** or budget for CAR 602.44 authorization; add NAV CANADA/NOTAM step to the launch checklist.
3. **Add a heater + insulation subsystem** with thermistor control loop (this is now in your constraints but not yet in the block diagram — add it to Figure 1).
4. **Raise battery endurance requirement to 4–5 h** including heater; redo the power budget with LoRa TX bursts at cold.
5. **Set u-blox dynamic model to airborne <1g**; fuse baro+GNSS altitude.
6. **Emit a community-compatible telemetry format** (radiosonde_auto_rx / SondeHub) in addition to your private frames.
7. **Cite the NASA NTRS Chin 2016 paper** in the report's design-constraints justification — it directly supports your cold-soak and power choices.
8. Add **landing/shock detection** as the primary Event-Mode trigger — it's the highest-value autonomous behavior for recovery, which your own client Q&A shows you care about.

## Sources

- Transport Canada — CAR 602.42/602.44 summaries, tc.canada.ca binder "High Altitude Object Incidents"; laws-lois.justice.gc.ca (SOR/96-433).
- ISED — RSS-210 (Annex F, 902–928 MHz), RSS-247 overview (yegmesh.ca regulatory summary for LoRa in Canada).
- u-blox — M10 series datasheets & portal: 80 km / 500 m/s operating limits, airborne dynamic model config.
- HabHub/SondeHub community, r/Lora threads, Dave Akerman's HAB site — 915 MHz HAB ranges (150–800 km), downward antenna practice, 2.5–3.3 h typical flight at 5 m/s / ~30 km burst.
- GitHub — PTHSonde, TBTracker(-RX), radiosonde_auto_rx, KHO-radiosonde, spacebridgehabpcb.
- NASA NTRS — Chin et al. 2016, "Avionics and Power Management for Low-Cost High-Altitude Balloons."
- Local datasheets — LAMBDA62 (+22 dBm, −148 dBm, SX1262), MS5611 (−40…+85 °C, 10–1200 mbar).