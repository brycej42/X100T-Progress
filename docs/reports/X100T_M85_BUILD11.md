# X100T M85 — Experimental build 11

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-19. **Build 11 exists, is isolated and opt-in (`X100T_EXPERIMENTAL_BUILD=11`), and reproduces build 10's
pixels in every compared workflow. Build 10 stays the reference. Builds 3–10 are unchanged.**

## 1. Source and identity

Upstream records were fetched read-only (`reports/m85-prov/upstream/`). Nothing was downloaded beyond the read-only
GitHub reads, and the build ran offline.

* **Base:** openfugaku-tools **20f74bccbfb3365cc6f18f51de063dd61777726e**, the merge of a private upstream change (2026-12-19), recorded in
  `reports/m85-prov/experimental/src11-revision.txt`. It contains:

  | Change | Commit | What it does |
  |---|---|---|
  | build 10's base | 406f443d | — |
  | timer | **59734163b** (2026-12-16) | counts EXR II periodic timer ticks upward in MMIO and clocked reads; it precedes a private upstream change, as the prompt requires |
  | a private upstream change | 96fc3e51 | X100T movie audio duplex |
  | a private upstream change | f05662e9 | the EXR II input frame that latches a raster runs at its length |
  | a private upstream change | c6bbc439 | L1 data-cache fill and write-back cost in virtual time; off by default |
  | a private upstream change | d75bf0bb | X-E2S RAW readout; **reference only**: an X-E2S board timing, not X100T evidence |
  | a private upstream change | — | ignore a zero write to the running timer count |

  That is 108 commits since build 10's base. Upstream main has since moved to b05cc863 (2026-12-20). a private upstream change
  (L1D timing for GRAIN optimization, 47320a5d) is reference only.
* **Unicorn:** pin e9e4219a, the same as build 10.
* **B-22:** build 11 is still needed. Upstream still lacks the screenshot power guard and its Python binding: every
  original string M81's patch edits is still present exactly once. `m85-b22.patch` (70 lines) applies the same edits.
* **Build:** `cargo build --offline --locked --release --no-default-features --features emulator`. A source
  replacement points the openh264-rs git dependency at the identical revision d88b8d96 under its old organization
  (`cargo-openh264.toml`). It took 9 min 51 s. No crate was downloaded; 17 uncached crates were not needed.
* **Package:** `m59-experimental/m85/pkg11/fujimod/_native.pyd`, sha256
  **6692a8b0dc1256d6e982dd652f3ec8710ed6c9a076dacc2cf036e9c9c1b772cf**. It is registered in
  `experimental/m63_loader/loader.py` as `'11'`; `test_loader.py` checks it.
* **Runner:** `run.py --data-cache-timing` passes `data_cache_timing=True` to `open_camera` and records it. The default
  is off.

## 2. Build 10 against build 11 (cache timing off)

`reports/m85_tools/build_compare.py` wrote the same 19 experimental-runner jobs for each build: default plan (stage G),
or stock (stage A) for boot, power and movie; the same scene; manual focus, f/8. Results:
`reports/m85-prov/build11/compare.json`.

| Workflow | Build 10 | Build 11 | JPEGs | Screens |
|---|---|---|---|---|
| stock boot, mod boot | completed | completed | — | mod boot identical; stock boot's first live-view frame differs everywhere by small values (the sensor frame sampled at another time), overlays identical |
| shooting menu | completed | completed | — | identical except one frame where build 11 has finished drawing the COLOR submenu that build 10 is still drawing |
| single, three singles | completed | completed | **byte-identical** | identical except the meter needle after the dial step |
| playback | completed | completed | byte-identical | likewise |
| RAW CONVERSION | completed | completed | pixels identical; one Exif timestamp second | identical |
| FILM SIM BKT | completed | completed | byte-identical (3) | likewise |
| DR BKT | completed | completed | pixels identical; frame 3's Exif timestamp second | likewise |
| AUTO POWER OFF 2 MIN | powers off at 2.13 G ticks, back to REC | the same, status powered-off | — | identical except the first live-view frame |
| power switch OFF/ON | off, back to REC | the same | — | identical except the first live-view frame |
| movie | **fails**: unmapped write at 0xfff6f000, PC 0x939e50 | **the same failure** | — | — |
| 1/15 … 1/1000 s | completed | completed | **byte-identical (7)** | identical except the meter needle |

* **All 20 JPEG pairs have identical pixels;** 18 are byte-identical. Every outcome is the same.
* **The screens differ only in timing transients:** the first live-view frame after boot, one menu frame mid-draw, and
  88 pixels of the exposure scale after the shutter-dial step (x 431–490, y 458–465: the live meter sampled at a
  slightly different virtual time). No difference persists.
* **Virtual time:** −2.3% to +1.8% (59734163b and a private upstream change change timer and input timing).
* **Movie:** the failure is an existing display-MMIO gap, unchanged by a private upstream change. It is recorded, not fixed.

**Shutter speeds (build 11; build 10 within ±1.8%):** JPEG completion comes 69.1–70.8 M virtual ticks after the press,
at every speed from 1/15 to 1/1000. At completion the screen is already live view with the REC overlay.
Exif records each nominal speed (1/15 … 1/1000 s, f/8, ISO 200), but mean JPEG brightness does not follow it (192, 170,
199, 177, 149, 93, 202): the emulator's shutter model wraps outside 1/60–1/500 (B-07). So only completion and live-view
return are claimed at fast and slow speeds, not exposure.

**RAW CONVERSION route:** idling more than about 1.2 G ticks at the conversion preview stops the camera (build 11:
powered-off). It does so on M81's plan too (`m85-rc-m81plan`, `m85-rc-arm-pb1`), so the cause is the route, not the
plan. With M81's timing (R:100, then OK) it converts. The stopped attempts are in `m85/attempts/bc-rawconv-watchdog`
and `bc-rawconv-idle`.

## 3. Cache timing on (separate performance experiment, build 11)

Five jobs ran with `--data-cache-timing`:

| Job | Virtual end ticks against off | Host time, off → on |
|---|---:|---|
| single | −6.6% | 27 s → 67 s |
| FILM SIM BKT | −21.2% | 29 s → 97 s |
| 1/60 s | −6.3% | 85 s → 167 s |
| 1/500 s | −6.4% | 94 s → 208 s |
| RAW CONVERSION | −6.4% | 38 s → 107 s |

**Pixels are identical in every JPEG.** Exif differs only in BrightnessValue (8.94 against 9.17, the live meter at a
different frame) and timestamps. Cache timing changes virtual timing only. The figures are X-E2S-calibrated costs (a private upstream change,
a private upstream change), **not X100T timing**, and nothing here is X100T performance evidence.

## 4. RAW CONVERSION task owner (passive stack peek)

After the conversion (default plan, no effect enabled), every task stack was read once (`PEEK:0xd65300:0x4e800`):

* **Task 27 is unchanged** at 496 B, its stock shot level.
* **Task 29** grows from 236 to 452 B. It is a second instance of the same entry 0x982104, at priority 6, stack
  [0xD7D300, 0xD7DF00), 3,072 B. Tasks 4 and 12 grow most overall.
* **Conclusion (DEVELOPMENT-ONLY: experimental build 11):** RAW CONVERSION's development does not run on task 27. Task 29 (same entry) is the
  candidate owner. Task 27's 1,320 B margin is therefore **not** RAW CONVERSION's. A conversion with effects remains
  unmeasured (B-28).

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
