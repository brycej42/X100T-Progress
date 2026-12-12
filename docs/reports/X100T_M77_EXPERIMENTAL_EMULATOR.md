# X100T M77: experimental emulator build 5

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

## Summary

- **Build 5 is FujiMod main at the M77 cutoff** (`4ecd0dcc`, 2026-12-11) plus one catalog fact (P12).
- **It is kept at** `m59-experimental/m77/pkg5`, outside the workspace. Builds 3 and 4 are unchanged.
- **Stock behavior matches build 4 in all 13 qualification pairs.** The only difference is one Exif DateTime second.
- **Recommendation B stands.** The approved emulator (`bd5b709e...`) stays the regression emulator. Builds 4 and 5 are opt-in, and build 4 stays the default.

## Identity

| Item | Value |
|---|---|
| Source | justjake/fujimod `4ecd0dcc63c47dd1249c8b021db488aa3cf725a7`, isolated worktree `m59-experimental/m77/src` |
| Unicorn | `e9e4219a9c394018a017fe7fe7348bf32d53cc1b` (pinned submodule) |
| Features | `--no-default-features --features emulator` (Unicorn only) |
| Local change | P12 only: `catalog/firmware/x100t/1.11/firmware.json` `generated_facts.cfgdata_location = {pointer, 12453704}` (`reports/m77-prov/experimental/m77-p12.patch`) |
| Binary | `_native.pyd` `d24b69cf42a860e4231085d1ee385b76f4d4c6e3c3a4cb1ef699317cc18776ac`, 213,127,168 B |
| Toolchain | Rust 1.101.0-nightly (2026-10-09), llvm-mingw 20261020 ucrt (`exp_env.sh`, `m77/env77.sh`) |
| Selection | `X100T_EXPERIMENTAL_BUILD=5` (`experimental/m63_loader/loader.py` `BUILDS`); default `4`; any other value refuses |

## Build history

1. **Attempt 1 (exit 101).**
   - Cause: Git's global `core.autocrlf=true` checked Unicorn's patches out with CRLF, and `git apply` reported a corrupt patch.
   - Fix: the isolated checkout was re-made with `core.autocrlf=false`.
2. **Attempt 2 (exit 0): binary `791b78b1...`.**
   - It boots stock to REC in 7.1 s.
   - Every X100T ADC-ladder control was unsupported, with "ADC calibration bytes are unavailable": MENU/OK, the selector, DISP/BACK, Q, AEL/AFL, the aperture ring and both dials (`reports/m77-prov/experimental/probe-controls-unpatched.out`).
   - Cause: main still lacks the X100T configuration pointer that M62's P12 supplied. My first patch check found the address only in generated files and was wrong.
   - The binary is kept at `m77/pkg5-unpatched-791b78b1` and is not loadable.
3. **Attempt 3 (exit 0, P12): binary `d24b69cf...`.** All 22 actuators are present (`probe-controls-p12.out`).

## Patch status against build 4 (P1-P12)

- **P1, P3 and P6-P11 are in main.**
  - P1: `Vec<(i64, f64)>`.
  - P3: integer -102.
  - P6: observation.
  - P7: `input_pending`.
  - P8: `native_device_inputs`.
  - P9: choice 0 first.
  - P10: `sensor_frame_clock`.
  - P11: `Rec(Exr2)`.
- **P12 is not in main.** It is re-applied as described above (B-19).
- **P2, P4 and P5 were not needed** for the qualification below.

## Stock qualification (stage A, no mod; same steps on builds 4 and 5)

Runs `m77-s-*-b4` / `m77-s-*-b5` (`reports/m77_tools/runs.py` group `qual`). The comparison covers every screenshot, every saved card file and every peek, byte for byte (`reports/m76_tools/pair_compare.py`, output `reports/m77-prov/qual-compare.json`).

| Check | Files compared | Result |
|---|---|---|
| Cold boot to REC | 3 | identical |
| MENU (SHOOTING 1 rows) | 22 | identical |
| Q | 10 | identical |
| Command dial in Q | 25 | identical |
| JPEG | 24 (1 card file) | identical |
| FINE+RAW | 24 (2) | identical |
| RAW only | 25 (1) | identical |
| Playback, return, shoot again | 21 (3) | pixels identical; the two JPEGs differ only in Exif DateTime (09:00:04 vs 09:00:03): build 5 reaches the shutter about 188,000 virtual ticks earlier, across a second boundary |
| Persistence (power cycle) | 40 (1) | identical |
| CONTINUOUS LOW | 46 (17) | identical |
| CONTINUOUS HIGH | 47 (17) | identical |
| FILM SIMULATION BKT | 34 (3) | identical |
| RAW CONVERSION from playback | 43 (2) | identical. Both end in supply-off with only the shot's RAF and JPEG stored: the key path is M72's mod-menu path and does not reach the store step under stock. This is not a build difference. |

## Mod on build 5

The naming runs were repeated on build 5 with the M77 plan (`m77-n25-*`, X100T_M77_RECIPE_INTEGRATION.md). The loader replays the approved emulator's recorded plan and verifies every recorded read first.

## Features only build 5 has

- **Eye-sensor status input** (X100T_M77_EYE_SENSOR.md).
- **Virtual MT5931 access point** (`--access-point`, synthetic values; X100T_M77_SMARTPHONE_COMMUNICATION.md, X100T_M77_PC_AUTO_SAVE.md).
- **Capture fixes from main:**
  - fujimod a private upstream change (output-bank latency);
  - a private upstream change (transfer completion);
  - a private upstream change's content (still readback, as 4b18c739).

  Their effect on X100T stock output is nil in every compared pair.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
