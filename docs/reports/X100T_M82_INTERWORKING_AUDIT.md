# X100T M82 — Thumb-2 interworking audit

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-16. Classification: **VERIFIED (static, every Thumb variant)**; functional equivalence in
X100T_M82_THUMB2_OPTIMIZATION.md. Tool: `reports/m82_tools/interworking_audit.py` →
`reports/m82-prov/thumb/audit-<files>.json`, one per variant (`X100T_THUMB` names the Thumb files). Host tests:
`tests/test_m82_interworking.py`.

## What is checked, from the linked ELF and its disassembly

1. **Every direct branch** (`bl`, `blx`, `b`, `b.w`) in the image. The source state comes from the disassembly's own
   decoding (an 8-digit ARM word, or Thumb halfwords). The target state comes from the target symbol's type and bit 0.
   A target outside the image is stock firmware, which is ARM. A Thumb `bl` (no state change) to ARM code, or an ARM
   `bl` to Thumb code, is a defect. Labels of every type are targets, not only FUNC symbols.
2. **Every linker thunk** (`__Thumbv7ABSLongThunk_*`, `__ARMv7ABSLongThunk_*`): its `movw`/`movt` pair must load the
   target symbol's value with the correct state bit, followed by `bx`.
3. **Every function word in the linked image** that holds a mod function's address (callback tables, pointers given to
   stock): it must be even for ARM functions and odd for Thumb functions. This is read from the linked words, not
   from symbol values.
4. **Installer symbols**: no symbol the Python installers write as an ARM BL, B or pointer (`still_effects.ArmSymbols`,
   the film menu's thunks) may be Thumb. `ArmSymbols` refuses Thumb names at build time as well.

## Results (final sources, SMOOTH SKIN linked)

| Thumb files | Thumb functions | ARM↔Thumb crossings | Branches to stock | Thunks | Branch defects | Word defects | Installer Thumb symbols |
|---|---|---|---|---|---|---|---|
| x100t_fx_profiles.c | 15 | 21 | 156 | 5 (all verified) | 0 | 0 | 0 |
| x100t_fx_directory.c | 17 | 13 | 156 | 2 (all verified) | 0 | 0 | 0 |
| x100t_fx_settings.c | 59 | 52 | 143 | 20 (all verified) | 0 | 0 | 0 |
| x100t_fx_recipes.c | 155 | 63 | 89 | 16 (all verified) | 0 | 0 | 0 |
| all four | 225 | 73 | 76 | 15 (all verified) | 0 | 0 | 0 |

The only linker veneers are the listed thunks. The raw veneer list named each one twice (FUNC table and symbol map),
and the tool now lists each once.

## First static audit (preserved)

`reports/m82-prov/thumb/audit-all.json` is the first audit of all four files, taken before the ARM entry markers and
before SMOOTH SKIN was linked (image 299,724 B). It found 79 function words with the wrong state bit and 13 Thumb
symbols that the installers would write as ARM words. Marking those functions `X100T_ARM_ENTRY` and the `ArmSymbols`
refusal brought both to 0 (the table above). The file is kept as the record of that attempt.

## Defects found by functional replay and fixed (M82)

Both were found by the dual-state replay (attempts archived in `m59-experimental/m82/tq-failed-1` and `tq-failed-2`):

1. **Thumb `bl` to stock firmware.** LLD turns a Thumb `bl` into `blx` only for STT_FUNC targets. Stock addresses
   assigned in `fx.ld` are NOTYPE, so 11 stock calls from Thumb code stayed `bl`, entering ARM code in Thumb state.
   Symptom: CPU0 invalid instruction at 0x99B912 (m82-tq-thumb-m49-lib-acros). Fix: `still_effects.arm_call_targets`
   moves every stock name called from a Thumb object out of `fx.ld` into a generated `.arm` assembly file as
   `.type %function` absolutes, so LLD emits `blx`. It refuses any called name that is not a plain `fx.ld` address.
2. **Thumb `bl` to an untyped assembly label.** `x100t_copy_original` in `mod/x100t_still_entry.S` had no
   `.type`. Symptom: invalid instruction at 0x5B4252 (m82-tq-thumb-m50-fav-assign; pre-fix
   `m82/thumb-all-fixed.dis` line 7478, `5a6e74: f00d f9e6 bl 0x5b4244`). Fix: `.type x100t_copy_original, %function`,
   and the build now refuses any Thumb call target defined without FUNC type.

The audit's branch check then gained the stock-target and label-target rules above, so both defect classes fail it
statically.

## ARM kept

- Every hook entry and naked or assembly routine stays ARM (all `.S` files are `.arm`).
- Every function stock calls through a pointer or a menu slot callback is marked `X100T_ARM_ENTRY`
  (`__attribute__((target("arm")))`, `mod/x100t_fx_settings.h`): 13 functions (12 in `x100t_fx_settings.c`,
  `x100t_fx_slot_icon` in `x100t_fx_recipes.c`).
- In-place replacements and unverified callbacks stay ARM.
- The default build is ARM and byte-identical with or without these markers. Thumb is opt-in per file through
  `X100T_THUMB`; the build is never switched to Thumb globally.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
