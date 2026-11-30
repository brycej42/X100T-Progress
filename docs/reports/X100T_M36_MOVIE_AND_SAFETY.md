# X100T milestone 36: movie refusal and targeted RAM safety (Gates 5–6)

*X100T research and development by Bryce Joles. Upstream evidence from FujiMod (Jake Teton-Landis; X30 warp work by frogboy33b), GPL-2.0, read only and cited by commit and line. No source was copied.*

2026-11-19. **NO SAFE REGION VERIFIED. No camera.**

## Gate 5: what the movie warp registers are

**The refusal is unchanged and not bypassed.** Our pinned model requires warp 0x24, 0x30 and 0x48 to be zero and 0x40/0x44 to be 4096. Stock movie writes **0x30 = 0x00040004** and **0x48 = 0x03E003E0** (M34/M35 records).

### Observations (static disassembly of the decoded firmware; `reports/m36-prov/warp_writers.txt`)

| Register | Writer | Built from (descriptor field → bits) | Range check | Movie value |
|---|---|---|---|---|
| 0x30 | `0x9394d0` in routine `0x93934c` | `[d+0x2C]` → bits 0–3, `[d+0x30]` → bits 16–19 | each ≤ 0xF, otherwise an infinite-loop trap | 4, 4 |
| 0x40 | `0x93956c` in routine `0x939548` | `[d+0]` → bits 0–12 | < 0x2000 | 0x1000 |
| 0x44 | `0x93958c` | `[d+4]` → bits 0–12 | < 0x2000 | 0x1000 |
| 0x48 | `0x9395a4` | halfword `[d+8]` → bits 0–14, `[d+0xA]` → bits 16–30 | none | 992, 992 |
| 0x4C | `0x9395d8` | `[d+0xC]`, `[d+0xE]`, 3 bits each | ≤ 7 | 1, 1 |
| 0x60–0xD8 | (the same configuration) | 31 words | — | **all 0x10000** |

**Callers.** Both routines are called back to back by the movie warp setup: `0x97ee4c` calls `0x93934c` with a descriptor on the stack, and `0x97ee54` calls `0x939548` with `param + 0x50`. The 0x30 fields come from `param + 0x20` and `param + 0x24`.

**Defaults.** A firmware initializer in the same region (`0x97ed04`–`0x97ed7c`) writes `param+0x50 = +0x54 = 0x1000`, `+0x58 = +0x5A = 0` and `+0x5C = +0x5E = 1`. Those are **exactly the values our pinned model accepts**. So the model implements the firmware's default configuration, and movie uses a different one.

### Upstream (read only, `reports/m36-prov/upstream/warp_rule_blame.txt`)

FujiMod main (`fb467534`) **relaxed the rule** in `ba7e34a812` "Complete X30 still capture through develop and JPEG" (frogboy33b, 2026-11-09, after our pin). It now requires only `0x24 == 0` and `0x4C == 0x10001`.

Its comment (lines 108–114) says that X30 1.03 programs 0x30, 0x40/0x44 (Q12) and 0x48 and a Q16 table from 0x60, that this reads as a radial distortion remap, and that the remap is "not derivable from the firmware". Upstream therefore latches these registers and passes the image through unchanged (identity). That is a modeling choice, not a recovered meaning.

### Hypotheses (unverified; not used to change anything)

- 0x40/0x44 = 0x1000 are Q12 scales of 1.0 (upstream's reading).
- If the 0x60 table is a radial gain table, the X100T's flat table of 1.0 would make its remap an identity whatever 0x30/0x48 hold. An identity pass-through would then be exact for this configuration. This rests on upstream's own unverified reading.
- 992 and 4 have no established meaning here.

### Missing model behavior and status

What's missing is a warp model that accepts nonzero 0x30/0x48 with a defined result. **Movie stays NOT-EXERCISED.** No model change was made.

**Second movie-path refusal.** Pressing Fn1, whose default assignment is MOVIE, after a menu session stopped the emulator with "scaler zero-chroma validity tags are unsupported" (`reports/custom-run/m36-explore-fn-custom.log`). This is a separate model gap on the movie path, recorded and not pursued.

## Gate 6: targeted questions

**F16's boundary.**

- The static `section_table` entry 2 has length `0x3A0000` = exactly 29 × 0x20000, so the reader's whole-block rounding adds nothing.
- The transfer ends at **exactly 0x4D0000**, with zero margin (M34).
- In every stock watch, the device write ends at 0x4D0000 (M32–M35).

**Assumption C (ascending whole-block fill): new static evidence, not a proof.**

- The reader `0x94cc64` does not loop over blocks.
- It range-checks the block index, then submits one request (block, count, destination `| 0x40000000`) to the NAND driver.
- The per-block advance is in the driver and the modeled controller.

So C still rests on emulator observation for the advance itself.

**Assumption A (the section table is unmodified when F16/F19 run): new static evidence** (`reports/m36-prov/section_table_refs.txt`).

| Scan of all decoded units | Result |
|---|---|
| movw/movt constants in [0x8A0000, 0x8A0170) or its alias | 6, all to the **pointer word 0x8A0000**: 5 in boot code (0x1DFC, 0x1F88, 0x1FC4, 0x41B8, 0x134FC) and the getter `0x920960` |
| Boot's constant-based store | via `[0x8A000C] + 4`; matches the one CPU write the M34 watch saw, **0x8A0188** (PC 0x1FA0), **outside** the entries |
| Literal words in range | 66, mostly unaligned (0x8A0089 ×17 …); the 13 word-aligned values inside the entries have **no** PC-relative load within reach, so code does not use them as constants |

**Conclusion.** No constant-address code path stores into the entries [0x8A0040, 0x8A016C). Stores through computed pointers or data-table pointers remain unbounded, so A is strengthened, **not proven**. F16 and F19 stay BOUNDED_STATIC_TABLE (conditional).

**Unchanged:**

- 10 UNKNOWN flash sites;
- 15 UNKNOWN register writes;
- DMA maps that reach the candidate;
- values: 1 bounded / 44 UNKNOWN / 1 UNSAFE_ESCAPE (a stack-slot address, not a proven candidate pointer);
- 1,028 held ABI sites, with 301 AAPCS-conditional sites not proven.

**Watch controls.** Positive controls (patched language DMA, mod CPU stores) and saturation notes are as in M32 and M35. M36 ran **no new stock-only memory session**, because the brief asks not to repeat the same method without new evidence. The M35 stock sessions stand: 0 candidate writes. The M36 picker runs load the mod by design, so any writes they make into the candidate are mod writes and are not stock evidence. Zero observed writes would not prove a safe region in any case.
