# X100T M83 — Thumb-2 qualification (Track A)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-17.

**Classification: QUALIFIED IN EMULATION as an opt-in configuration.** It is not the default
(X100T_M83_DEFAULT_CONFIGURATION.md section 3), and nothing here establishes hardware safety.

| Measure | Value |
|---|---|
| Configuration | `X100T_THUMB="x100t_fx_profiles.c x100t_fx_directory.c x100t_fx_settings.c x100t_fx_recipes.c"` |
| Thumb image | 306,428 B, headroom 21,252 B, SHA-256 0dd055e5… |
| ARM image | 320,700 B, SHA-256 c5c5097c… |
| Thumb saves | 14,272 B |

## 1. Kernel IT state (a private upstream change, adapted)

The X100T 1.11 kernel returns from exceptions by writing only the SPSR's control and flag fields from a register, then popping
r0-r3, r12, lr and pc with the CPSR restored, at
0x40360, 0xd0360 (r1) and 0x438f4, 0xd38f4 (r0). Writing only those fields leaves the SPSR's IT bits unwritten, so an interrupt inside a
Thumb-2 IT block would resume with stale IT state.

`still_effects.install()` handles this as follows:

- It checks the four stock words.
- For Thumb images only, it writes `msr spsr_cxsf, rN` (`KERNEL_STATUS_WRITES`). The two encodings differ only in the
  field mask.
- ARM images keep the stock words.

| Evidence | Result |
|---|---|
| Static (`tests/test_m83_evidence.py`) | the stock words and the following return are pinned; the mask difference is 0x60000 |
| Native peeks, Thumb (m83-probe-kernel-thumb; frozen m83-probe-stk4k-thumb, stkb-thumb) | `01f06fe1` / `00f06fe1` (`cxsf`) at all four sites |
| Native peeks, ARM (m83-probe-kernel-arm; frozen stk4k-arm, stkb-arm) | the stock `01f069e1` / `00f069e1` |

## 2. Route repairs

M82's comparison had two sources whose recorded drives no longer reached their screens on the current menus.
`reports/m83_tools/thumb_qual.py` (`ROUTES`) replays them with repaired drives:

- `m57-u-page`: the DATE STAMP page, reached from CREATIVE EFFECTS without the library row;
- `m64-u-back`: UPDATE RECIPE > BACK on a live ACROS recipe.

Both states use the same repaired drive.

## 3. Interworking audit (`reports/m83_tools/interworking_audit.py`, frozen source)

| Check | ARM image | Thumb image |
|---|---|---|
| Thumb functions / ARM functions | 0 / 357 | 225 / 163 |
| Crossing edges (all blx or thunks) | 0 | 73, 0 defects |
| Function words, installer symbols, film-menu thunks in Thumb | 0 | 0 |
| Conditional cross calls; IT-block cross calls | 0; 0 | 0; 0 |
| Thumb indirect transfers (all interworking forms) / non-interworking pc writes | 0 / 0 | 4 / 0 |
| Stack misaligned at a call (AAPCS 8) | 0 | 0 |
| Push/pop register mismatch | 0 | 0 |
| VFP/NEON in Thumb objects | 0 | 0 |
| Thumb relocations / unexpected types | 0 / 0 | 4 / 0 |
| `X100T_ARM_ENTRY` functions linked ARM | 13 of 13 | 13 of 13 |
| Assembly → Thumb calls (each a checked crossing edge) | 0 | 21 |

The outputs are `reports/m83-prov/interworking/{arm,thumb}-frozen.json`. The pre-freeze audit (`*-default.json`,
images 320,412/306,268) is kept as recorded.

## 4. Comparisons (21 replayed sources, 42 runs, approved runner, `m83-tq83-{arm,thumb}-*`)

Each source run is replayed twice from its recorded arguments: as the ARM image and as the Thumb image. Compared per
pair:

- every output file byte for byte;
- JPEG pixels separately;
- run.json's failure, photos, store, state, peek, pickers, records, passes and card tree.

`classify` attributes every difference (`reports/m83-prov/thumb/compare.json`, `classify.json`):

| Source | Identical | Attributed differences | Unexplained |
|---|---|---|---|
| m52-u-picker, m55/m56/m57-u-page, m58-q-clamp-trace, m66-c-page-pass1, m67-r-apply | yes (7) | 0 | 0 |
| m49-lib-acros, m54-l-expired, m48-reset-back, m64-u-back, m64-m-acros-off-final-pass1, m81-rsf-0-l32 | no | 2 each, timing | 0 |
| m50-fav-assign, m53-r-eterna-halt, m81-rsf-0-l6524 | no | 3 each, timing | 0 |
| m79-v-c1-off | no | 3: 2 timing, 1 image-layout peek | 0 |
| m50-save-every | no | 4, timing | 0 |
| m47-recall-build | no | 4: 2 timing; the card image differs but its files are identical; 3 stock record-counter bytes in NAND | 0 |
| m81-pipe2-every-l32 | no | 6: 4 timing (log tick, a timer word in mod state, the card tree's revision, chart wait); 2 image-layout peeks | 0 |
| m64-w-acros | no | 9: 6 timing; 3 of the 6 JPEGs differ only in the Exif time (pixels identical) | 0 |

Timing means tick counts, wait-instruction counts and halt timestamps. These move because the two images differ in size
and code path length. Image-layout peeks read addresses whose contents depend on the image layout.

**Total: 21 pairs, 0 unexplained differences.**

- Every run finished without failure.
- Three runs have no `.exit` file: the first dispatcher was stopped to add workers, and their own records show
  `failure: None`.
- The still pass is ARM code in both images. Its recorded span is the board-wide instruction count between its entered
  and exited words, polled every 500,000 instructions, so it counts every task and idle loop that runs meanwhile.
  - Of the 13 pairs that shot, 8 have equal spans.
  - Five differ by 0.5–2.5 M instructions (at most 2.6%): m49-lib-acros, m50-save-every, m54-l-expired, m79-v-c1-off
    and m81-pipe2-every-l32.
  - `classify` does not attribute these spans; like the tick fields, they move with timing.
  - JPEG pixels and card files are identical in all 21 pairs.

**Thumb execution, functionally.** In the Thumb image the recipe, directory, settings and profile code is Thumb
instructions (225 functions, section 3). Every pair that exercised it produced the same library, card files and screens
as ARM: library listing, save, favorites, UPDATE, page navigation and recall.

## 5. Thumb execution, directly (`reports/m83_tools/thumb_exec.py`)

Two native runs (approved runner) replay m83-b26-list: M79's card, RECIPES opened, both rows listed. One uses the ARM
image, the other the Thumb image. Each watches, read only and from the first instruction (`--watch-ranges`), the mod
state that the boot-time directory scan and library load write: `x100t_fx_directory` (STATE + 0x2200, 0x100 B) and
`x100t_fx_recipes` through `x100t_fx_library` (STATE + 0x2400 to 0x2640).

Each recorded store PC is mapped to the FUNC symbol that contains it in that image's own ELF and disassembled in that
state (`reports/m83-prov/thumb/exec/analysis.json`). Both images were rebuilt for their symbol tables and reproduce the
frozen SHA-256s.

| Measure | ARM image (m83-probe-thumbexec2-arm) | Thumb image (m83-probe-thumbexec2-thumb) |
|---|---|---|
| Image | 320,700 B | 306,428 B |
| Watch records / bound reached | 307 / no | 307 / no |
| Store sites in the image | 13, all in ARM functions | 13, all in Thumb functions |
| Sites at PC = 2 mod 4 (fetchable only in Thumb state) | 0 | **7** |
| Bytes stored by mod code | 311 | 311 |
| Functions and bytes per function | same | same |

Examples:

| Function | ARM image | Thumb image |
|---|---|---|
| `fx_directory_reset` | 0x5a6ac0 `e7c10002 strb r0, [r1, r2]` | 0x5a69b0 `5488 strb r0, [r1, r2]` |
| `entry` | 0x5a6f98 `e58c0000 str r0, [r12]` | 0x5a6cc4 `f8cc 0000 str.w r0, [r12]` |
| `fx_films_load` | 0x5a9edc `e4c01036 strb r1, [r0], #54` | 0x5a8c58 `f800 1b36 strb r1, [r0], #54` |
| `library_listed` | 0x5adf4c `e5810020 str r0, [r1, #0x20]` | 0x5ab7ac `6208 str r0, [r1, #0x20]` |

The four Thumb files therefore execute in Thumb state natively and produce the same state as ARM.

- No IT-block store was in the watched set: where the ARM code stores conditionally (`strne` in `closed`), the Thumb
  code branches with `cbz`.
- The first pair started its watch with a drive token after boot and recorded nothing. It is kept in
  `m59-experimental/m83/attempts/thumbexec-drive-watch`.
- `tests/test_m83_evidence.py` reads these results back.

## 6. Full regression with Thumb images

The whole test suite ran with `X100T_THUMB` set (boot tests included), under the M83 write guard
(`reports/m83-prov/thumb/thumb-regress.log`):

- **3,678 passed, 0 failed**, 1,465.8 s.
- With that environment `still_effects.build()` links the 306,428 B Thumb image (checked separately), so every
  test that builds and installs the mod used it.
- **Handled faults: 79**, with the same per-test distribution as M82's final regression (`m42_tools.av_history`).
  Thumb added no new fault.

This run was a qualification run, not the final regression: emulator jobs were running at the same time. The final
regression runs the default ARM configuration alone (X100T_M83_REGRESSION.md).

## 7. Stack

Static bounds are identical to M82 in both images (28 of 28; the still pass is 1,568 B). The below-bound watch
recorded no Thumb or ARM mod access deeper than that (X100T_M83_STACK_MARGIN.md).

## 8. Not established

- Thumb on hardware.
- Interrupt timing inside IT blocks on a real core (the emulator executes the corrected exception return, but the
  conditions that need it were not provoked deliberately).
- The `-Oz` Thumb candidates (measured in X100T_M83_COMPILER_OPTIMIZATION.md, not qualified).

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
