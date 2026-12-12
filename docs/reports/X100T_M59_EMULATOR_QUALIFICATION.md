# X100T M59: emulator qualification, approved and experimental

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles. The experimental emulator is FujiMod (Jake Teton-Landis and contributors, GPL-2.0), built unmodified apart from the adapters listed here.*

2026-12-05.

**Adoption recommendation: C (blocked for the X100T).** The experimental emulator builds and loads, but at the pinned upstream revision it cannot build an X100T board, so no stock capability could be qualified in it. The approved emulator stays the only qualified environment and was not replaced, rebuilt or redirected.

## 1. The two environments

| | Approved | Experimental (opt-in only) |
|---|---|---|
| Location | `workspace/.tools/x100t-dev/fork/fujimod/…/_native.pyd` | `<HOME>/Documents/Fuji-X100T/m59-experimental/pkg/fujimod/_native.pyd` |
| Source | fork of FujiMod pinned at `8ecd0309` (2026-11-02) with the workspace's recorded changes (bus1 charge controller at 0x0A) | public FujiMod `98e18fef3ba438b17f2c9bde06bc032f284059a9` (2026-12-04T17:47:51-08:00), cloned from https://github.com/justjake/fujimod.git; Unicorn submodule `a98625a8ed6db488adf64fb082c031d78d8a8cbf`; GPL-2.0 |
| Binary | sha **bd5b709e…ada8**, 130,189,824 bytes, unchanged; guarded by `emulator_identity` and the launcher | build 6: sha **8d1bc5c0ee6d56647ade2d9665517358c87ed83c8c74b952bdbde349dcb75152**, 194,155,008 bytes |
| Selection | the default; the launcher and its identity guard were not touched | only by sourcing `m59-experimental/exp_env.sh` from that directory (it refuses elsewhere) and putting `pkg/` first on `sys.path`; sets `X100T_EXPERIMENTAL_EMULATOR=1` |
| Toolchain | as sealed in `records/m58-end` | all downloaded for M59 into `m59-experimental/` (nothing copied from protected directories): rustup-init (sha 38027d51…), nightly-2026-10-10 (rustc 1.101.0-nightly 32dba69d6, host x86_64-pc-windows-gnullvm); llvm-mingw 20261020 ucrt (zip sha fd5462b7…, clang 23.1.4); uv 0.13.1 (zip sha 3b2661a4…), Python 3.14.8; maturin 1.16.0, cmake 4.5.1, ninja 1.13.2, numpy 2.5.5, pillow 13.0.0, pytest 9.2.0, jsonschema 4.26.0, zstandard 0.26.0, capstone 5.0.9; libjpeg-turbo 3.2.1 (tar sha c27ad72a…), static, no SIMD |
| Build command | — | `cargo build --locked --release --manifest-path bindings/python/module/Cargo.toml --lib --no-default-features --features emulator` |

The complete identity, with every download and binary hash, is in `reports/m59-prov/experimental/identity.json` (`reports/m59_tools/collect_experimental.py`).

## 2. Building the experimental emulator (six attempts; all adapters preserved)

| Attempt | Failure | Adapter (in `exp_env.sh` or a patch file, never in a protected tree) |
|---|---|---|
| 1 | Unicorn `qemu/int128.h` typedef conflict on llvm-mingw | `CFLAGS_x86_64_pc_windows_gnullvm=-DCONFIG_INT128` |
| 2 | `pkg-config` not found | `tools/src/pkg-config.c` → `tools/bin/pkg-config.exe`: answers only for libjpeg and `--version` |
| 3 | `create_symlink` needs a privilege on Windows; camera-mount payloads could not find `clang` | `adapters-unicorn-symlink.patch` (copy on Windows); `CLANG=…/clang.exe` |
| 4 | camera-mount payload link | `LD_LLD=…/ld.lld.exe` |
| 5 | libjpeg missing | libjpeg-turbo 3.2.1 built static; `LIBJPEG_STATIC=1` |
| 6 | **success** | — |

Loading needs `os.add_dll_directory` for llvm-mingw's runtime (libc++, libwinpthread) and the Python base (python3.dll). Logs: `reports/m59-prov/experimental/build*.log`.

## 3. Booting the X100T in the experimental emulator: blocked

Full record: `reports/m59-prov/experimental/qual_BLOCKER.md`. In order:

1. `selected firmware has no observation facts`: upstream's native boot (`crates/emulator-boot/src/lib.rs:337-343`) requires REC observation facts, which exist only for x70/1.10, xe2/4.11, xe2s/1.11, xm1/1.50 and xt10/1.31. Upstream's own table lists x100t-111 as `Started(Exr2)` (plans; no REC observation). That test reads no firmware and builds no board.
2. With an experimental-only observation adapter (`adapters-x100t-observation.patch`), the next refusal is `body x100t plan: missing field 'options'`. Upstream's X100T construction leaves eight option-carrying devices without startup inputs.
   - The adapter's values: the established X100T ui_mode, pending_mode, menu_active and menu_node; the other five addresses projected from X70 offsets and labeled; never consumed.
3. With bare `{"kind": …}` inputs for seven of them (`adapters-x100t-device-inputs.patch`; the convention X-E2, X-E2S, X-M1 and X-T10 use; no values invented), the next refusal is `invalid type: floating point '-102.0', expected i64`.
4. **Stop:** an upstream code defect. `catalog-construction/src/parts.rs:90` stores bridge optics positions as `Vec<Vec<f64>>`, while the plan and lens models take `(i64, f64)`. Integer data does not help (attempt q5). Fixing it means changing upstream Rust source, which is emulator development rather than an adapter, so M59 stopped as its brief requires.

The workspace's own board layer cannot drive the new binary either: `emulator.browser_factory.make_board` calls the removed `Board.analog_inputs` (attempt q2).

Upstream's X100T results (November, wasm browser camera) were not reproduced. At this revision the browser path goes through the same `prepared` step (`bindings/javascript/emulator/src/camera.rs:338`).

## 4. Stock qualification, side by side

Approved results are M59 runs (`reports/custom-run/m59-*`, stock `--control`) or the sealed regression that M59 reran (3,235 + M59 tests). "Upstream reported" is never a local pass.

| Capability | Approved emulator | Experimental emulator | Upstream reported (not local) |
|---|---|---|---|
| Cold boot | **pass**: boot to REC (UI mode 3, system 1); the shot was taken at 1.43 G emulated instructions (`m59-q-stock-jpeg`) | **blocked** (§3) | wasm boot to the first-start menu (`056bef79`) |
| Shutdown | **pass**: stock power-off before media save (`m59-b-rawrestart2-a`, save point "after stock power-off"); M38/M39 power-off tests in the regression | blocked | — |
| LCD live view | **pass**: stock REC overlay on the panel (`m59-f-evf`, `m59-f-grid-calls`) | blocked | live view, P 1/640 f/5.6 ISO 200 on color bars |
| EVF live view | **not observed**: one panel is captured; after EVF/OVF the OSD leaves it | blocked | — |
| Menus | **pass**: SHOOTING 1–2, SET-UP 1–3, SCREEN SET-UP, drive menu (`m59-f-setup*`, `m59-f-screen-setup`, `m59-b-drive-menu`) | blocked | first-start menu |
| JPEG | **pass**: DSCF0001.JPG 4896 × 3264, EXIF X100T, f/2.0, 4 s, ISO 200 (`m59-q-stock-jpeg`, sha 92bd051f…) | blocked | 4896 × 3264 JPEG |
| Playback | **pass in the regression** (`test_playback.py`); not separately rerun in M59 | blocked | playback |
| RAW+JPEG | **pass**: DSCF0001.RAF 33,166,848 bytes + JPEG (`m59-b-rawrestart2-a`) | blocked | — |
| All nine sizes | **pass in the regression** (M56–M58 size runs, `test_m58_*`) | blocked | — |
| Settings and SD persistence | **pass for JPEG cards** (`m59-b-rawrestart-b` restarts and shoots DSCF0002; M53/M57 tests); **fails for RAW cards** (card model, `X100T_M59_BLOCKER_RESOLUTION.md`) | blocked | — |
| Aperture and shutter | **partial**: EXIF records the emulator's default exposure; live view unmetered (SS/F dashes); ring and dial inputs not exercised in M59 | blocked | iris on the bus1 bridge stepper |
| AF and MF | **not modeled**: AF-S shown and the AF frame moves; no focus device | blocked | one physical focus axis (`a098e639`) |
| OVF | **not modeled**: the EVF/OVF lever is accepted; no optical output | blocked | — |
| Movie | **refused** (scaler, reproduced) | blocked | 3 s 60 fps with audio; DSCF0001.MOV |
| Wireless | **not exercised** | blocked | WIRELESS COMMUNICATION screen with a placeholder capability reply |
| CL/CH burst | **no file, no refusal** (`m59-b-burst-cl2/3`) | blocked | — |

**Differences caused by modeling** (approved emulator):

- Exposure is not metered: SS and F show as dashes, and EXIF records f/2.0, 4 s.
- Focus and OVF are absent.
- RAW cards cannot be restarted (sparse card bound).
- The movie scaler rule refuses.
- Burst saves nothing.

None of these was changed.

## 5. Regression and faults

- **Baseline, before any change** (`reports/m59-prov/baseline/`): 3,235 passed, 0 failed, 0 skipped; 0 input mutations of 5,749; 79 handled reports at the baseline sites; 0 activations.
- **Final regression:** see `TEST_RESULTS.md` (Milestone 59) and `reports/m59-prov/final/`.
- The experimental environment has only this qualification report. It is not equivalent to the full regression, and none of its runs counts toward one.

## 6. Recommendation

**C: blocked for the X100T.** Evidence:

- the X100T board does not build at `98e18fef` (§3);
- the workspace runner is API-incompatible with the new binary;
- no stock capability passes there.

What would change it to B or A:

1. Upstream (or a separate, authorized emulator-development task) makes the construction's optics type agree with the plan model.
2. The X100T gains observation facts and startup inputs for its devices.
3. A stock boot to REC then succeeds in the experimental environment, and this matrix is rerun there before any mod run.

The approved emulator was not replaced and remains the default.

NO DEEP RESEARCH. NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

**Correction (M60, 2026-12-05):** the RAW-card description above is superseded. A RAW+JPEG card restarts (`m60-r-rawrestart-noshot`); the refusal is the run card's 81,920-sector host sparse-allocation budget, reached by a second RAW write in the card's lifetime with or without a restart (`m60-r-raw-two-shots`). See `X100T_M60_RAW_CARD_PERSISTENCE.md`.
