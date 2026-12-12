# X100T M77: source provenance

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

This report records every external source used in M77, what was copied or built, and the permission basis.

## Summary

- **No upstream source file was copied into the X100T workspace** (`.tools/x100t-dev`) in M77.
- Naming at creation is our own C, written against our own M50/M64/M76 code.
- The eye-sensor input and the virtual network are used through the published FujiMod API of build 5. The runner calls `serial_status_input` and the `access_point` option. No FujiMod code is copied.
- **Build 5** is FujiMod built locally with one local catalog fact (P12, below). It is kept outside the workspace and is not redistributed.

## Components

| Component | Repository | Revision | Path | Author(s) | License | Permission | Hash | Destination | Local modifications | X100T changes | Tests |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Experimental build 5 (`_native.pyd`) | justjake/fujimod | `4ecd0dcc63c47dd1249c8b021db488aa3cf725a7` (main, 2026-12-11 16:42:55 -0500) | `bindings/python/module` (`--no-default-features --features emulator`) | FujiMod contributors (commit by Chris Rudmin) | GPL-2.0-only (`Cargo.toml` license, `LICENSE`) | Public license. Read-only fetch authorized by Bryce (2026-12-11). Local build only, not redistributed | `d24b69cf42a860e4231085d1ee385b76f4d4c6e3c3a4cb1ef699317cc18776ac`, 213,127,168 B (with P12). The unpatched build `791b78b1...` is kept at `m77/pkg5-unpatched-791b78b1` and is not loadable | `Fuji-X100T/m59-experimental/m77/pkg5` (outside the workspace) | **P12 only** (`m59-experimental/m77/m77-p12.patch`): `catalog/firmware/x100t/1.11/firmware.json` `generated_facts.cfgdata_location = {kind: pointer, address: 12453704}` (0xBE0748), the fact M62 added to build 4. Without it, every X100T ADC-ladder control (MENU/OK, selector, DISP/BACK, Q, AEL/AFL, aperture ring, both dials) was unsupported ("ADC calibration bytes are unavailable"). X70 1.10's catalog declares the same fact. The checkout was re-made with `core.autocrlf=false` after attempt 1 failed (CRLF corrupted `patches/translated-code-backing.patch`). | None | `experimental/m63_loader/test_loader.py::test_m77_build_selection_is_explicit`; stock qualification runs (X100T_M77_EXPERIMENTAL_EMULATOR.md) |
| Unicorn (vendored by FujiMod) | FujiMod's pinned submodule | `e9e4219a9c394018a017fe7fe7348bf32d53cc1b` | `crates/emulator-cpu-unicorn/vendor/unicorn` | Unicorn Engine authors | GPL-2.0 (Unicorn/QEMU) | As above | submodule commit | inside build 5 | None (FujiMod's own patches applied by its build) | None | as build 5 |
| Python package (`fujimod/`) | justjake/fujimod | `4ecd0dcc` | `bindings/python/python/fujimod` | FujiMod contributors | GPL-2.0-only | As above | tree at the revision | `m77/pkg5/fujimod` | None | None | as build 5 |
| Eye-sensor input method | the private upstream repository (a private upstream change, `tools/walkthroughs/stock/view-mode.py`); justjake/fujimod `2a8647d38aaf1967519e70aeafb22b96111ac51b` (frogboy33b) | the private upstream repository `<private rev>` | read only | tho160; frogboy33b | the private upstream repository: no license file at the cutoff; FujiMod GPL-2.0-only | Read for the fact only, no code copied: the eye sensor is byte 1 bit 0 of control bus 0's status target | n/a | n/a | n/a | Runner step `EYE:0/1` (our code) | eye runs (X100T_M77_EYE_SENSOR.md) |
| Virtual access point / PC | justjake/fujimod (`emulator-parts-wifi`, `emulator-parts-wifi-network`; a private upstream change, a private upstream change) | `4ecd0dcc` | API only | itsties | GPL-2.0-only | Used through build 5's API; nothing copied | n/a | n/a | n/a | Runner option `--access-point` with synthetic values (`reports/m77-prov/network/*.json`) | wireless runs |
| Upstream PR metadata | GitHub API (gh, read only) | at the cutoff | `reports/m77-prov/upstream-prs.json` | n/a | n/a | Read-only access authorized | file hash in seal | workspace (metadata only) | n/a | n/a | delta index |

## Permission notes

- **the private upstream repository has no license file at the cutoff.** Access to the repository does not establish redistribution rights. M77 copies no the private upstream repository source and uses it only for facts and methods. Any future copy is recorded here as PERMISSION UNESTABLISHED until a license or the author's permission is recorded.
- **FujiMod is GPL-2.0-only.** Build 5 is a local, unmodified build. If any modified build is ever distributed, the GPL-2.0 source obligations apply.
- **No contact upstream.** Nothing was posted, pushed, opened or commented.

## Toolchain of build 5

- Rust `1.101.0-nightly (32dba69d6 2026-10-09)` (nightly-2026-10-10, repo-local rustup).
- llvm-mingw `20261020-ucrt-x86_64`, `CFLAGS -DCONFIG_INT128`, static libjpeg (`m59-experimental/exp_env.sh`).
- `Cargo.lock` sha256 `375456561c7ee584ef368d1b6d599149853da5b767776e785092d591a813ad0a` (`--locked`).
- Build logs:
  - `m77/build-m77-attempt1-crlf.log` (exit 101);
  - `m77/build-m77-2.log` (exit 0, 6 min 14 s, unpatched);
  - `m77/build-m77-3-p12.log` (exit 0, with P12).

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
