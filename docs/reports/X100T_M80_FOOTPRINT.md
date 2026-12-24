# X100T M80 — linked-image footprint (Track H)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-15. Link-map analysis: `reports/m80-prov/layout-m80.json`, the largest 40 objects. **Classification: DEFERRED.** Nothing was relocated, compressed or deduplicated.

## 1. Image

| | M79 | M80 |
|---|---|---|
| Linked image | 311,828 / 327,680 B | **313,204 / 327,680 B** |
| Headroom | 15,852 B | **14,476 B** |
| Change | — | **+1,376 B consumed** (`x100t_playback.c`, text 1,367 B, plus alignment) |

No bytes were recovered.

## 2. Inventory of the largest objects

| Object | Bytes | Section | Lifetime / mutability |
|---|---|---|---|
| grain working set (patterns 32,768; canvas 30,720; filtered 16,384; lanes 12,288; table 8,192; template bins 4,096) | 104,460 | `.bss` | per shot; mutable |
| Chrome `tables` (`struct x70_chrome_tables`, static in `x100t_still_effects.c`) | 50,372 | `.bss` | prepared by `x70_chrome_prepare`, kept between shots; mutable at prepare, read during the pass |
| `x100t_halo_tables` | 36,168 | `.state_bss` (state region, not the image) | persistent |
| `fx_recipes` | 35,100 | `.bss` | recipe library |
| light-leak tables | 6,144 | `.bss` | per shot |

**What counts against the image:**

* `.bss` objects in the image region count against the 327,680 B limit, because the region holds them.
* `.state_bss` does not count.
* The Chrome tables are generated, not stored: their linked-image cost is their `.bss` reservation.

## 3. Options

| Option | Chrome tables | Finding |
|---|---|---|
| A. Deduplicate identical constants | not applicable | they are generated at prepare, not constants. No duplicate constant tables of note were found among the 40 largest |
| B. Compact lossless representation | possible for the input curves, not the 50,372 B working table the pass indexes | not measured; would add a per-pass decode |
| C. Generate into verified scratch | **the realistic candidate**: prepare into the shot's lease (2,466,592 B, X100T_M80_RUNTIME_MEMORY.md), as VIGNETTE does | saves about 50 KB of image. It costs one prepare per pass (unmeasured), and makes Chrome depend on the lease. RAW CONVERSION has no lease, so Chrome would stop applying there unless it keeps a fallback. Every film and lease state would need requalification, with bit-exact output against today's |
| D. Load from storage | not applicable | no established, qualified loading and ownership contract; SD is not a substitute for resident memory |
| E. Share equivalent tables between effects | none found | the Chrome and FX Blue tables are one structure already |

**Not implemented** in M80. The brief accepts only changes that preserve functionality and improve an actual constrained resource. Option C would trade linked-image bytes for lease bytes and lose Chrome in RAW CONVERSION. Its measurements were not made:

* execution time;
* bit-exact output;
* failure behavior.

It is ranked for M81. A relocation would not be reported as recovered RAM.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
