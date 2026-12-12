# X100T M63: experimental mod loader

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-05. **Status: WORKING (experimental, opt-in).** The sealed mod loads into experimental build 4, verified byte for byte, and it runs there. The approved emulator, its launcher and the approved regression are unchanged.

## 1. Experimental build 4 (unchanged in M63; not rebuilt)

| Item | Value |
|---|---|
| Source | public FujiMod `98e18fef3ba438b17f2c9bde06bc032f284059a9` (2026-12-04T17:47:51-08:00), tree `m59-experimental/m60/src` |
| Local patches | P1–P11 (M60), P12 + 3 tests (M62). Ledger: `m60/PATCH_LEDGER.md`; patch `m60/m62-p12.patch` (`eb73e155…`). Twelve files carry real changes; the other 48 differ only in line endings |
| Catalog changes | `catalog/bodies/x100t/body.json` (P3, P8, P9), `catalog/firmware/x100t/1.11/firmware.json` (P6, P12), `configurations/emulator/x100t-111/run.json` (P10), regenerated schemas (P4, P5) |
| Executable | `m60/pkg4/fujimod/_native.pyd`, sha `376033b0c02eeebd5bd53dfa0af5685ba870ff4516f15f48a63968ea5d313058`, 194,171,904 bytes |
| Toolchain | `exp_env.sh` + `m60/env60.sh`: Rust nightly-2026-10-10 (repository-local rustup), llvm-mingw 20261020 ucrt x86_64, static libjpeg, `CFLAGS … -DCONFIG_INT128` |
| Build | `cd m60/src && cargo build --locked --release --manifest-path bindings/python/module/Cargo.toml --lib --no-default-features --features emulator` |
| Run configuration | `Board.open_camera(body='x100t', firmware='1.11', firmware_files={update: FPUPDATE.DAT, boot_rom: ff80 bootrom}, settings={'language': 'en'}, sd_card={present, files {}}, picture='bars', date='2026-10-25T09:00:00', boot_cache=False)` |

## 2. Approved loader architecture (reused, not rewritten)

| Part | Approved implementation | Emulator dependence |
|---|---|---|
| Image | `still_effects.build`: clang/arm-ld → `fx.bin` (292,116 bytes); `memory_layout.image_layout` checks it | none (host build) |
| Film adapter and menus | `power_cycle.boot_install`: region `emulated-ram-region.bin` (manifest sha) at the first unit; `FilmMenu` word rows with stock-word and guard checks; 12 hooks | `board.inspect_memory` / `write_memory` / `run` / `instructions` |
| Effects install | `still_effects.install`: emptiness checks, the image at `0x5a0000`, state at `0x5f0000`, every hook preceded by a stock-word check | same four calls |
| Settings | the mod reads and writes `FUJIMOD/FXSETS.BIN` on the card itself | none |

The only API difference that mattered: the approved board has `inspect_memory`, the experimental one has `read_memory`. Both packages are named `fujimod`, so the approved package and the experimental one cannot be imported into one process.

## 3. Design: record with the approved installer, replay on the experimental board

1. **`reports/m63_tools/install_plan.py`** runs the unchanged approved path (`--native --media reports/custom-run/build7`) through the canonical launcher. A proxy board forwards every call and records:
   - boot data writes, each with its pre-write bytes;
   - every `FilmMenu` row exactly as planned (address, stock word, new word, guard, stage);
   - the 12 hooks;
   - every read the installer verified and every write it made.

   Output: `reports/m63-prov/plan-build7/plan.json` + `plan.bin`. Blob sha is recorded; no JSON payload exceeds 128 bytes.
   - 111 rows, 12 hooks;
   - 418 boot writes, 54 install reads, 93 install writes;
   - image 292,116 bytes.
2. **`experimental/m63_loader/loader.py`** replays the plan.
   - **Boot phase:** the approved `boot_install` conditions (conversion slot, stock word plus guard, hook stock word, sentinel, text), each write checked against its pre-write bytes and read back.
   - **Install phase:** every recorded read compared byte for byte, every write checked before and read back after, then the whole image read back and hashed.
3. **`experimental/m63_loader/run.py`** is the opt-in runner, separate from `src/x100t_dev`.

**Refusals:**
- firmware ≠ `8c84b29e…`;
- emulator ≠ `376033b0…`;
- plan not recorded by the approved emulator `bd5b709e…`;
- blob hash differs;
- optional `--code-sha256` differs;
- any read or pre-write mismatch;
- an incomplete boot install;
- a guest store into the mod regions.

There is no fallback binary or partial install. The approved launcher still selects only the approved emulator.

**Loaded image:** sha `812584f4fee58337c125ab936ac24f779a2db0dce578404a42e9c6a00396e963` (292,116 bytes). Every image built from the sealed sources today has this hash, including the builds of the M62 regression.

## 4. Loader correction L1 (the only one)

- **Difference:**
  - The approved emulator starts guest RAM at zero, and its installer refuses mod regions that are not zero.
  - Experimental build 4 starts RAM at `0xFF`. Stage B found exactly two of the 53 verified reads different: `0x5a0000` (328,192 bytes) and `0x5f3000` (36,168 bytes), both `ff…` against `00…`.
- **L1:**
  - At the first unit, the loader checks that the identity-mapped mod regions `0x4d0000`–`0x600000` hold one uniform byte. Guest stores to them are watched from the first instruction; firmware units are already resident at instruction 0, so that watch covers 0 instructions.
  - It then zeroes them and reads back zero.
  - From the boot install to the install (about 150 M instructions), stores to the image and state `0x5a0000`–`0x600000` are watched: 0 stores.
- **Unchanged:** every later approved check, including the emptiness reads, which stay byte-exact.
- **Not relocated:** no mod byte was moved, and no memory domain was forced.

## 5. Staged qualification (runs in `m59-experimental/m60/qual63/`)

| Stage | Run | Result |
|---|---|---|
| A. Stock boot | `m63-a-stock` | REC, no error |
| B. Read-only observation | `m63-b-observe` | 53 install reads checked; 51 equal (every stock instruction word, the 3.4 MB tile-site arena); 2 differ (the RAM fill, §4) |
| C. Validation without install | in every load: `verify` | 0 mismatches after the boot phase |
| D. Load and readback | `m63-d-load` | boot: 123 rows and hooks, 418 writes (166,792 bytes); install: 93 writes (333,600 bytes), 54 reads; image readback `812584f4…` |
| E. Initialization | `m63-g-*` | the mod's entries run (menus draw, effects apply) |
| F. Native menus | `m63-g-menu6` (s08, s09), `m63-c-picker` (s06) | SHOOTING MENU 6, FILM EFFECTS, GRAIN picker, IMAGE QUALITY with ULTRAFINE / ULTRAFINE+RAW |
| G. Full mod | all `m63-g-*`, `m63-b-wb-*`, `m63-h-persist` | loaded every time; 0 mismatches |
| H. Capture and persistence | `m63-g-grain`, `m63-h-persist`, `m63-c-picker` | `X100T_M63_EXPERIMENTAL_COMPATIBILITY.md` |

**Reproduce:**
1. In the approved workspace: `python -m x100t_dev.launch --log reports/launch-log -- reports/m63_tools/install_plan.py OUT`.
2. In `m59-experimental` after `. ./m60/env60.sh`: `python <workspace>/experimental/m63_loader/run.py OUT --stage G --plan OUT --code-buffer-commit STEPS…`.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
