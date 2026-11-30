# X100T M47: advanced photographic effects (2026-11-29)

Emulator only. Runtime: fork `bd5b709e…` plus `code_buffer_commit` `1df1d8e8…`. Measurements are in
`X100T_M47_IMAGE_QUALITY.md`; evidence is in `reports/m47-prov/`; runs are in `reports/m47_tools/runs.py`.

## 1. Specification and engines

**The FujiMod manual** was read on 2026-11-29 as a read-only fetch of fujimod.com/docs/manual (film-effects, grain-effect-and-clarity, manual and menu indexes). Nothing was sent and no account was used.

| Effect | Manual | Engine available | Authorization | M47 result |
|---|---|---|---|---|
| Halation STRENGTH | OFF · WEAK · MEDIUM · STRONG · ULTRA; ULTRA not defined | Taylor's (four gains) | Bryce, M44 | ULTRA added: original extension |
| Halation SIZE | REALISTIC · MEDIUM · LARGE, "how far the glow spreads"; every strength example uses REALISTIC | Taylor's (fixed radii) | Bryce, M44 | added: original extension |
| Grain TEXTURE | named, **no options listed** | Taylor's grain: strength and size only | Bryce, M43 | **BLOCKED**: no option names to implement, none invented |
| CLARITY | +5 … −5; midtones, highlights/shadows protected, 0 skips | none local | — | added: **original approximation** |
| Smooth skin | **no manual page** (404; not in the manual or menu indexes) | none | — | **not implemented**: nothing documented |
| Extended NR, extended tone | separate manual pages (noise-reduction, tone) | none local | — | not started |

**Sources.** No source was copied. Taylor's grain, Color Chrome and halation, and our X100T halation adaptation, are built unchanged; their hashes are in `records/m47-end`. Our code is:
- `mod/x100t_clarity.c`;
- the extension and integration code in `mod/x100t_still_effects.c`;
- storage and recipes in `mod/x100t_fx_settings.*` and `mod/x100t_fx_recipes.c`;
- the menu in `src/x100t_dev/fx_menu.py`.

## 2. Halation SIZE and ULTRA (our extensions; the engine is unchanged)

How the engine controls spatial extent (`adapted/x100t/halation`):
1. Excess above threshold 244 is pooled into 16 px cells, on a 306 × 204 grid at 4896.
2. The excess is weighted by the darkest area within 8 cells.
3. It spreads three ways, each by three running-sum box passes: core radius 1, halo 5, red halo 7 (9 for RED).
4. The light is interpolated bilinearly and added in linear light.

The radii are bounded at 1–16 cells, gain at ≤ 1024, linear light at 65535, and channels by `usat`.

**SIZE** scales the halo and red-halo radii. Core, threshold, surround test and gain are unchanged.

| SIZE | Factor | halo / red (RED) radii, cells | Approx. px at 4896 |
|---|---|---|---|
| REALISTIC | 1 (the engine's own) | 5 / 7 (9) | 80 / 112 |
| MEDIUM | 7/5 | 7 / 10 (13) | 112 / 160 |
| LARGE | 9/5 | 9 / 13 (16) | 144 / 208 |

The box passes are running sums on the same reduced planes, so the memory is unchanged and cost follows only the lit area.

**ULTRA** is STRONG's gain × 25/16: WARM 400, NEUTRAL 200, RED 475, against the engine's bound of 1024. This continues the engine's own progression of about 1.6× per step (WARM 96 → 160 → 256). It is not FujiMod's ULTRA, whose definition the manual does not give.

**Menu:** the HALATION EFFECT page lists STRENGTH (with ULTRA), then COLOR, then SIZE, in the manual's order (`reports/m47-prov/images/halation-page-lists.png`).

## 3. CLARITY (original approximation, `mod/x100t_clarity.c`)

1. Fine: the mean luma of each 16 × 16 cell (Q8).
2. Coarse: fine, smoothed by two separable box passes of radius 4 cells (about 64 px).
3. Per pixel: Y += amount × 0.12 × m(Y) × (fine − coarse), both bilinear between cell centers.
   - m(Y) = 4Y(255 − Y)/255², which is 1 at mid gray and 0 at black and white.
   - Cb and Cr are not touched.

So clarity acts on structure of roughly 16–100 px, not on single-pixel detail or noise. It is not sharpening, and 0 returns before touching the plane.

**Storage, menu and recipes:**
- Stored as key 7: 0 → 0, 1–5 → +1…+5, 6–10 → −1…−5. Existing files read 0.
- The row CLARITY on the FILM EFFECTS page lists +5 … −5 in the manual's order (`images/clarity-row-list.png`).
- Recipe key: the schema's existing integer `clarity`, which earlier bodies accepted only at 0.

## 4. Processing order (our implementation; not a claim about Fujifilm's or FujiMod's)

1. Stock development, with the film simulation, before the plane exists.
2. At the begin seam: cache maintenance, then **clarity → Color Chrome (with FX Blue) → grain → halation**, then maintenance. Grain is never sharpened, and halation's glow is not treated as structure.
3. Stock encode, with crop and resize to the chosen IMAGE SIZE, then JPEG.

In RAW+JPEG the pass runs once, on the preview encode, and the JPEG encode is recognized as a repeat (M45).

**Every effect together** (grain WEAK LARGE, ULTRA LARGE, Color Chrome and FX Blue STRONG, clarity +3; run `m47-all-effects`):
- every stage ran;
- the lease peak stayed at 503,168 bytes;
- the pass took 1.66 billion emulated instructions.

No effect disables another.

## 5. Memory contract (emulated; nothing here is physical safety)

| Item | Bytes | Owner and lifetime | Bounds and failure |
|---|---|---|---|
| Lease | one slot of stock group `0x22` (2,466,592) | acquired in begin when halation or clarity is on; released before returning | refused lease: the effect is skipped (`lease_skips`) and earlier effects stay |
| Clarity planes | 3 × 124,864 (cells, u16) + 2 × 1,224 = 377,088 | taken from the lease, 32-byte aligned, rewound before halation | refuses (−12) if the grid exceeds the planes |
| Halation planes | 503,168 | from the lease, as before; SIZE does not change it | as before |
| **Peak** | **503,168**, unchanged | | |
| Tables | halation tables and the clarity midtone table (256 B) in the mod region | persist between shots | candidate region `[0x4D0000, 0x600000)`, **unverified** |

Concurrency is the M45 contract: other slots of group `0x22` that stock held were avoided by address. That slot availability is still inferred from emulated sessions.

## 6. C1–C7, RESET and persistence

| Check | Result |
|---|---|
| **C1–C7:** seven slots saved with distinct films and effects (including ULTRA, LARGE, MEDIUM), then each recalled over OFF | film and all values exact for every slot; the pages show the recalled values |
| **Custom slot with clarity** | C3 recalls clarity −2 along with the rest |
| **Cold boot** | values restored; 0 saves; the shot is pixel-identical to the first boot's |
| **Cancel** (BACK from a list) | unchanged (M46 rule; same path) |
| **SETUP › RESET › SHOOTING MENU RESET**, confirmed OK | stock settings reset (film ASTIA → PROVIA); FILM EFFECTS values and all eight saved effect sets unchanged; 0 saves; the next shot still applies the effects |

**RESET:** stock's semantics are kept. The effects aren't stock settings, so they don't reset.

**Proposal, not implemented:** if effects should reset too, add a native row such as FILM EFFECTS › RESET (OK/CANCEL in stock's confirmation style) that sets the current values to OFF and leaves C1–C7 alone. The SHOOTING MENU RESET path would stay as stock.

## 7. Recipe compatibility

- **Host editor** (`recipe_editor.py`): it accepts `halation_strength: Ultra`, `halation_size: Realistic/Medium/Large` and integer `clarity` −5…+5. It refuses out-of-range values and booleans.
- **Existing recipes** lack the new keys and keep SIZE REALISTIC and clarity 0, which is what they rendered before. The format version is unchanged, the new keys are optional, and card exchange is unaffected.
- **Emulator evidence:** an editor-written recipe with the new keys and an old-style one both recall exactly (`m47-final-recipe-c1`/`c2`).

The recipe struct is still 38 bytes (asserted). Its array moved from `STATE + 0x2100` to `STATE + 0x2400`, clear of the directory at `0x2200`.

## 8. Blockers

- **Grain TEXTURE:** no documented options, and no engine parameter.
- **Smooth skin:** undocumented, and no engine.
- **Extended NR and tone:** not started.
- **Burst and movie:** not exercised (bursts skip the pass by design).
- **Clarity cost:** about 1.04 billion emulated instructions per shot. Making it cheaper is a follow-up.
