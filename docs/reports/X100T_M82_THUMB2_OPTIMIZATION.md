# X100T M82 — Thumb-2 optimization

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-16. Track B (primary). Classification: four-file Thumb-2 build **VERIFIED (emulator, opt-in)**: static
interworking on every variant, and functional equivalence on 19 of 21 replays (the other two fail identically in both
states). Default build **unchanged: ARM**. Hardware: **UNEXERCISED**.

## Baseline and savings

ARM baseline: the M82 default image, **320,412 B**, against a capacity of 327,680 B (headroom 7,268 B). Every variant
below is the same sources built with `X100T_THUMB` naming the Thumb files. Nothing else changes: same `-Oz`, same link
script, same BSS.

| Thumb files | Image (B) | Saving (B) | Headroom (B) | Thumb functions | Linker thunks |
|---|---|---|---|---|---|
| none (default, ARM) | 320,412 | — | 7,268 | 0 | 0 |
| x100t_fx_profiles.c | 319,900 | 512 | 7,780 | 15 | 5 |
| x100t_fx_directory.c | 319,548 | 864 | 8,132 | 17 | 2 |
| x100t_fx_settings.c | 318,588 | 1,824 | 9,092 | 59 | 20 |
| x100t_fx_recipes.c | 309,788 | 10,624 | 17,892 | 155 | 16 |
| **all four** | **306,268** | **14,144** | **21,412** | 225 | 15 |

The four single-file savings sum to 13,824 B. Together the build saves 320 B more, because calls between the four files
stop crossing states and need no thunk (15 thunks instead of 43). M81 had estimated 14,978 B for these files from
object sizes; the linked saving is 14,144 B. The difference is the 13 functions kept ARM (`X100T_ARM_ENTRY`) and the
thunks.

## What stays ARM (and why)

- Hook entries, naked routines and every `.S` file: stock branches into them in ARM state.
- The 13 functions stock calls through pointers or menu slot callbacks, marked `X100T_ARM_ENTRY`.
- In-place replacements and every unverified callback.
- `x100t_still_effects.c`, the effect engines and the playback/RAF/shape files: they are not in the Thumb set, so the
  still pass is ARM in every variant.
- The build is never switched to Thumb globally; `X100T_THUMB` names files.

Interworking evidence: X100T_M82_INTERWORKING_AUDIT.md (0 branch defects, 0 word defects, 0 Thumb installer symbols,
every thunk verified, on every variant). Two defects found by replay were fixed before the qualification below.

## Functional qualification

Tool: `reports/m82_tools/thumb_qual.py`. It replays 21 recorded approved-runner runs from their recorded arguments
twice, as the ARM image (`m82-tq-arm-*`) and as the four-file Thumb image (`m82-tq-thumb-*`), then compares the
outputs (`compare` → `reports/m82-prov/thumb/compare.json`) and attributes every difference (`classify` →
`classified.json`).

The sources cover the recipe library and BY FILM, save of every effect, favorites assign, the recipe picker,
tone/ISO halts, LIGHT LEAKS expired, the settings pages of M55–M57, ULTRAFINE clamping, FILM EFFECTS RESET, recall
across a rebuild with card and NAND, WB SHIFT recipes, MONOCHROMATIC COLOR, SETTING CONTROL pages, recipe apply,
VIGNETTE with C1, native RESIZE with the playback hooks (L 3:2 and L 65:24), and every effect at once with SMOOTH SKIN
STRONG and the pipeline instrumentation.

| Result | Runs |
|---|---|
| Exit 0 in both states | 19 sources (38 runs) |
| Exit 1 in both states, same failure | m57-u-page ("Row 1 not reached"), m64-u-back ("Row 3 not reached") |
| JPEG pixels equal | 19 of 19 (every photo of every run) |
| Panel screenshots byte-identical | 19 of 19 |
| Card files byte-identical (every file on the saved card) | every run that saved a card |
| Differences not attributed | **0** |

**Attributed differences (all timing or layout):**

- Ticks in `state.log` and the instruction marks in `halt.modes`: the Thumb image reaches the same points slightly
  sooner (end marks −0.06% to −0.14%).
- `chart-route.jsonl`: only `descriptor.waited_instructions` differs.
- One JPEG's bytes (m64-w-acros DSCF0006): three EXIF date/time strings read 00:02:21 against 00:02:20. The pixels are
  identical.
- The card's write revision counter (1715 against 1714, 2052 against 2044); every file on the card is identical.
- `nand.bin` of m47-recall-build: 3 bytes inside a stock sequence-numbered record. Two counter fields are each one
  higher in the Thumb run, and the record's last byte differs (152 against 150). This is read as time counters plus
  a checksum, from the bytes only.
- Peeks: addresses recorded from the original ARM layout name different objects in the Thumb layout (layout, not
  behavior). In the fixed state area, only `x100t_fx` word 51 differs: `FX_LOG` row 0's `repeat | now << 1`.

**The two failing replays.** Both drives use absolute menu rows recorded before M66 and M67 added rows. They fail at
the same key in both states, so they are not a Thumb effect. They do not qualify their own paths, and they are listed
for M83.

## Memory and cost

- **Resident memory:** the image region 0x5A0000–0x5F0000 is a fixed reservation of 327,680 B. Thumb shrinks the image
  inside it by 14,144 B, which raises headroom from 7,268 B to 21,412 B. **No reserved RAM is eliminated:** the region,
  the state area, the lease and BSS are unchanged. M81's 50,372 B Chrome tables stay in BSS either way.
- **Stack:** the still pass bound is 1,568 B in both states. Recipe save drops from 160 to 152 B and the settings tick
  from 248 to 244 B. Films load and manage run grow by 4 B (X100T_M82_STACK_MEASUREMENTS.md).
- **Execution cost:** the still pass is ARM in both states. Its measured instruction counts agree in 15 of 19 runs. The
  other four differ by 0.5–1.5 M of 227–1,717 M; the sampling quantum is 0.5 M. Menu and recipe work in Thumb shows no
  measurable cost: every run reaches the same states, and reaches them sooner.

## Decision

The default stays ARM. The four-file Thumb build is kept as a qualified opt-in
(`X100T_THUMB="x100t_fx_profiles.c x100t_fx_directory.c x100t_fx_settings.c x100t_fx_recipes.c"`). Adopting it by
default waits for the two drifted replays to be rebuilt from current rows and rerun (M83). The opt-in recovers
14,144 B of headroom when capacity is needed.

## Unsuccessful attempts (preserved)

- `m59-experimental/m82/tq-failed-1`: the first replay. Thumb `bl` into stock (invalid instruction at 0x99B912), fixed
  by `arm_call_targets`.
- `m59-experimental/m82/tq-failed-2`: the second replay. Thumb `bl` to the untyped label `x100t_copy_original`
  (0x5B4252), fixed by `.type` and a build refusal.
- `reports/m82-prov/thumb/audit-all.json`: the first static audit (79 word defects, 13 Thumb installer symbols)
  before the ARM entry markers.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
