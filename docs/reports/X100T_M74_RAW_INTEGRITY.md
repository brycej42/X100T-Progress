# X100T M74 — the plan-c / plan-d RAW difference

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-10. Track A. Experimental build 4 (`376033b0…3058`), X100T 1.11 (`8c84b29e…dd3d`). **Status: cause established. The sensor samples really differ, and the cause is the lens focus position at the moment the sensor latches its exposure. In AF-S the lens is still moving at the shot, and the plans advance virtual time at different rates. With manual focus the difference disappears: plan-c, plan-d and stock give byte-identical RAFs. No RAW was modified, and no mod processing writes RAW data.**

## The original observation (M73)

`m73-k-raw-pc-b` (plan-c) and `m73-k-raw-pd-b` (plan-d) in `m59-experimental/m60/qual73`. Both RAFs are preserved there and were only read.

| Condition | Value |
|---|---|
| Builds | plan-c (`reports/m72-prov/plan-c`, code `f327ac37…`, blob `4f28369a…`); plan-d (`reports/m72-prov/plan-d`, code `cc9adf19…`, blob `a749a5d6…`) |
| Emulator | experimental build 4, `--code-buffer-commit` (correction `1df1d8e8…`) |
| Scene | `m70-tone` (720×480 BMP, sha `395d7025…`), `capture_sensor`, white luminance 10000 |
| Exposure | manual 1/250 s, f/8, ISO 200, DR100, PROVIA |
| Settings | HIGHLIGHT +1.5 (stock +1, half 4), SHADOW −1.5 (stock −2, half 1), FINE+RAW |
| Capture | AF-S (default), one `SHOT` (full press 4 M instructions, release, 600 M) |
| Inputs | identical steps; only the read-only `PEEK` of each plan's own tone report address differs |

## Tool

`reports/m74_tools/raf_dissect.py`, written for M74. No RAW library is installed. It parses:

* the RAF container (offsets at 84–108);
* the CFA record directory (u32 count, then u16 tag, u16 size, data);
* the embedded JPEG's segments.

It checks the payload against the recorded dimensions: tag 0x100 = 3296 × 4992 = 16,453,632 samples, plus **1,024 trailing samples** in the 32,909,312-byte payload. It compares each region separately and locates CFA differences by row, column, X-Trans 6×6 phase and level. Outputs: `reports/m74-prov/raw/*.json`, summary `reports/m74-prov/raw/summary.txt`.

## Where the original pair differs

| Region | Equal? |
|---|---|
| Container header | no: 4 bytes, the embedded-JPEG length and the offsets after it |
| Embedded JPEG | no (265,432 vs 264,374 bytes) |
| CFA record directory (22,096 bytes) | **yes** |
| CFA payload | **no: 866,460 of 16,453,632 image samples (5.27%), plus 14 of the 1,024 trailing samples** |

So this is category **A, actual sensor sample values**, not metadata or padding. Its shape:

* every row is touched;
* the signs are balanced (432,337 +, 434,123 −) and the mean is unchanged (2262.965 vs 2262.966), with |d| ≤ 37;
* it is spatially clustered: a differing sample has a differing 4-neighbor in 88.5% of cases, against a 5.3% base rate;
* it grows with level (2.3% of samples below 256, 8.9% from 8,192 to 16,384).

This is local re-blurring. It is not a gain, offset or noise change.

## Reproduction (`m59-experimental/m60/qual74`, runs `m74-r-*`)

| Comparison | Differing CFA samples |
|---|---|
| plan-d vs plan-d (rerun) | 0, files byte-identical |
| plan-c vs plan-c (rerun) | 0, files byte-identical |
| M73 plan-d original vs M74 rerun | 0, files byte-identical |
| M73 plan-c original vs M74 rerun | 0, files byte-identical |
| plan-c vs plan-d | 866,474 (as M73) |
| **stock (stage A) vs plan-d** | **0** |
| **stock vs plan-f** (M73 final) | **0** (plan-d and plan-f RAFs byte-identical) |
| stock vs plan-c | 866,474 |

Everything is deterministic (category F excluded). Only plan-c departs from stock. In stage A the same key presses left HIGHLIGHT at −2 and SHADOW at 0, so neither tone setting nor live-view table content decides the RAW.

## Earliest divergence: virtual time during the shot, with the lens moving

* **Focus motor.** `DEV:i2c-motor-bridge` (read only) reads position **−42 just before the shot and −35 just after** in all three runs (`m74-r-*-f`). The full press starts AF-S focusing, and the lens is still moving during the exposure.
* **Sensor latch.** The sensor model latches the lens focus when the exposure latches (experimental source `crates/emulator-parts-sensor/src/sensor.rs`: `focus_shift_mm`, "Latching captures focus"). It renders defocus blur from that position (lens model `defocus_circle_um`).
* **Virtual time.** Before the shot the plans are at the same instruction count and tick (511,270,291). The shot step runs the same 604 M instructions in every plan, but advances virtual time differently:

| Plan | Ticks at the end of the shot step |
|---|---|
| plan-d | 602,769,745 |
| plan-f | 602,769,729 (16 ticks behind, same RAW) |
| plan-c | 602,706,336 (63,409 ticks behind) |

Plan-c's shot code reaches the exposure latch at a different point of the lens travel, so the latched focus and the rendered blur differ.

### The test: manual focus (`m74-r-*-mf`, `S:focus_mode_selector:M`)

* The motor rests at −109 before and after the shot.
* **plan-c vs plan-d: 0 differing samples, RAF files byte-identical, embedded JPEG included.** Stock vs plan-d: 0 differing samples.
* The plans still differ in ticks (plan-c 224 behind), so time alone changes nothing once the lens is still.

## Classification

**E (capture conditions: focus at exposure), made visible by G (guest timing).** It is a property of the emulated single full press in AF-S: focusing has not finished at the latch. It is not a RAW-path defect of any plan.

* No mod code writes the sensor payload. Plan-d and plan-f equal stock in this capture.
* Plan-d and plan-f's identity to stock **here** is not a guarantee: any change to shot-time guest work can move the latch along a moving lens.

## Consequences

* **RAW preservation statements need manual focus** (or a focus settled before the full press). M74 runs that compare pixels use `S:focus_mode_selector:M` (`reports/m74_tools/runs.py`). M73's identical-CFA result (1/500 s, AF-S) stands for its own runs; it held because the timing matched, not because it was controlled.
* **M72's plan-c reading is corrected.** M72 attributed plan-c's small JPEG differences to keys 200–224 left at the anchor. In manual focus the plan-c and plan-d RAFs, embedded JPEG included, are byte-identical. That combined-photograph difference came from focus timing. Plan-c's live view (keys 200–224) still differs from plan-d; M73 traced those keys to live view. The M72 plan-c reproduction is preserved, and plan-d stays the tone implementation.
* **Not explained:** manual focus at −109 gives a CFA mean of 3,363 against 2,263 in AF-S at the same 1/250 s, f/8. The lens model's response to focus position was not examined.

## Not changed

No RAF, RAW assertion, plan or emulator was modified. The two M73 RAFs are unchanged in `qual73`.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
