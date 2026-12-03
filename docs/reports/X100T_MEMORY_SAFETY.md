# X100T memory safety

*FujiMod by Jake. X100T research and development by Bryce Joles.*

2026-11-05. Offline only.

**NO SAFE REGION VERIFIED.**

Everything the adapter does today is emulated RAM at `0x4d0000`, for research only. Nothing here supports placing code on a camera.

## Why X70's region cannot be reused

Verified statically: X100T's resident unit 2 runs `0x130000`–`0x4c3a98`. On X70 it ends at `0x3723e4`. About 1.4 MB that is unused after X70's unit is initialized X100T data, including the text table at `0x4c2230` and the last bitmap record at `0x4c3a80`.

## Census

`src/x100t_dev/memory_census.py` compares 4 KiB pages of the low 32 MiB on stock X100T with no adapter, across boot to REC, menu, one single photo, playback and back. `reports/boot/census1/census.json`.

Of 8,192 pages: 5,872 held nonzero data at some stage, 412 changed after REC, 3,323 lie outside loaded units.

Largest pages outside loaded units that stayed zero and unchanged:

| Range | Size | Note |
|---|---|---|
| `0x4c4000`–`0x600000` | 1,264 KiB | Holds the adapter's emulated region |
| `0x7c0000`–`0x840000` | 512 KiB | |
| `0x63000`–`0xa0000` | 244 KiB | |
| `0xf3000`–`0x130000` | 244 KiB | |

**What this does not show.** A quiet page in one session may be used by movie, bracketing, Wi-Fi, USB, firmware update, RAW conversion or a mode the emulator lacks. Memory the emulator models differently may also differ. Bracket and film runs have not been added to the census.

## Heap

Matched to X70's documented allocator by code shape. `sbrk` is at `0x9cc798`, malloc at `0xbdb8f4`.

| Item | Value | Grade |
|---|---|---|
| Break word | `0xb681c8` | Verified statically |
| Initial break | `0xdd2b00` | Verified statically |
| Hard limit | `0xf52b00`, the start of unit 5 | Verified statically |
| Break at REC, Japanese | `0xdf6000` | Verified under emulation |
| Break at REC, English | `0xe16000` | Verified under emulation |
| Break after bracket | `0xdf8000` Japanese, `0xe19000` English | Verified under emulation |

The heap can legally grow to the limit, so anything between break and limit belongs to the allocator even when it looks empty. X70 notes that the stock application clears BSS and heap in SD image mode; the same on X100T is **Unknown**.

## Language changes memory

Same session in two languages (`reports/boot/census-jp`, `census-en`):

| Range | Japanese | English |
|---|---|---|
| `0x6e0000`–`0x720000` | Written | Written |
| `0x720000`–`0x7c0000` | **Written** | Quiet |
| `0x7c0000`–`0x840000` | Quiet | Quiet |

So a range can look free in one language and be in use in another, the same font-bank trap Jake recorded on X70 (`research/mod-region.md`). `0x7c0000`–`0x840000` is **not** a candidate until the largest fonts are tested: Chinese, Korean and other languages have not been run.

## Sentinel write-watch

After Jake's X70 method. `src/x100t_dev/sentinel_probe.py` fills ranges with `0xa55a5aa5` before the first instruction, then checks every word through boot, menu, photo, playback and bracket, in Japanese and English. `reports/boot/sentinel-jp`, `sentinel-en`.

| Range | Words changed | Meaning |
|---|---|---|
| `0x4d0000`–`0x600000` | **0** | Untouched |
| `0x7c0000`–`0x840000` | **0** | Untouched in these languages |
| `0x4c4000`–`0x4d0000` | 12,288, all of it | Overwritten: the padded load |
| `0x63000`–`0xa0000` | 32,173 | Written in `0x63000`–`0x826b0` |
| `0xf3000`–`0x130000` | 32,165 | Written in `0xf3000`–`0x112690` |

The last three all looked quiet to the page census, because stock writes zeros there. **The census alone is misleading; use the sentinel.** The results were the same in both languages and already final at REC.

This catches writes only. Sentinels placed by the host do not model every memory path on hardware.

### Chinese (simplified)

Chinese was set through the native menu and confirmed by screenshot (`reports/boot/zh-menu/menu-panel.png`). Its first run stopped on the second shot at `0xfff79830`: stock asked for graphics copy control 2, which the model refused. This was a **missing model**, not corruption. See `X100T_CHINESE_GRAPHICS_STOP.md`. With control 2 modeled in the local fork, the session finishes, and the census (`census-zh3`) completes:

| Range | Japanese | English | Chinese |
|---|---|---|---|
| `0x720000`–`0x7c0000` | Written | Quiet | **Written** |
| `0x7c0000`–`0x840000` | Quiet | Quiet | Quiet |
| Heap break after REC | `0xdf6000`–`0xdf8000` | `0xe16000`–`0xe19000` | `0xe16000`–`0xe19000` |

## `0x7c0000`–`0x840000` is permanently rejected

**Traditional Chinese overwrites all 131,072 words of this range during boot** (`reports/boot/lang/ext-b`), and its census shows `0x6e0000`–`0x8a0000` written as one block (`census-b`). It is a font bank in that language. Japanese, English, Simplified Chinese, Korean and Arabic leave it untouched, so testing fewer languages would have kept it as a candidate. Zero writes in five languages proved nothing here, which is why zero observed writes must never be read as safe.

Jake's generated target `targets/x100t-111.json` (private source) lists this range as `located-1`. That file is unchanged; `X100T_REPORT_FOR_JAKE_REGION.md` is ready for Bryce to share.

**Scratch audit:** one allocation overlapped it, `still_effects.py`, in Japanese sessions where the range was unused. It moved to `0x5a0000` and reproduced the same hashes. A test now fails if any source other than the sentinel tools names this range. Sentinel tools keep it only to keep watching it.

## Extended session

`src/x100t_dev/sentinel_extended.py`: sentinel filled before the first instruction, no adapter, in Japanese, English and Chinese (`reports/boot/ext`).

| Stage | `0x4d0000`–`0x600000` | `0x7c0000`–`0x840000` |
|---|---|---|
| Boot to REC | 0 | 0 |
| Photo | 0 | 0 |
| Playback, image change, display modes | 0 | 0 |
| Menu pages | 0 | 0 |
| Film bracket, three frames | 0 | 0 |
| Auto power-off to supply off (about 118 s) | 0 | 0 |
| Cold boot from the saved media (English) | 0 | 0 |

Words changed, per stage, the same in all three languages. Ten more languages then ran the same session without power-off (`reports/boot/lang`), each confirmed by screenshot: Korean, Traditional Chinese, Arabic, Russian, Dutch, Italian, Portuguese, Spanish, German and French. `0x4d0000`–`0x600000` stayed at 0 in all 13 languages, and `0x7c0000`–`0x840000` failed in Traditional Chinese, as above. **Zero observed writes does not prove a region safe**: it says nothing about reads, other paths, other languages, or hardware that the emulator does not model.

Not covered: the remaining languages, movie, RAW and RAW conversion, panorama, continuous drive, USB, Wi-Fi, format, firmware update, a full card and failed writes.

### MMIO values

Every MMIO write through that session was checked for a value inside either candidate (`reports/boot/ext2`, about 6 M writes and reads per run, no overflow). 37 to 38 distinct registers matched, and most values are plainly packed fields. Only these page-aligned ones could be addresses, and their meaning is **Unknown**:

| Register | Value | Writes |
|---|---|---|
| `0xfff19508` | `0x810000` | 33 |
| `0xfff4413c` | `0x540000` | 4 |
| `0xfff44324` | `0x810000` | 2 |
| `0xfff4533c` | `0x5a0000` | 4 |
| `0xfffb30e4` | `0x800000` | 187 |
| `0xfffb3124` | `0x800000` | 561 |
| `0xfffb3154` | `0x800000` | 4 |

No sentinel word changed in these sessions, so no modeled device wrote there. A real device the emulator does not model could still do so. **No DMA target overlaps it stays UNKNOWN.**

### Guard faults

`src/x100t_dev/guard_hits.py` logs every entry to stock's handlers `0x8a073c` and `0x8a07f0`. The emulator models PMSAv7 aborts and leaves retry to stock. **One abort in the whole session, in the first boot phase** (`reports/boot/guard-hits2`, stubs in at 300,000 instructions, Japanese): a prefetch abort at `0x1cf4fa8`, return `0x1cf4fac`, SPSR `0x53`, before REC. None follows through menu, photo, playback and bracket, 6.1 G instructions. This traces the demand-load path: execution enters the guarded range above `0x1cc0000`, stock's handler takes it, and the guard windows then close. That order matches the guard values recorded earlier; the link between this one fault and the load is Inferred. The overlays used afterward, including the JPEG seam at `0x1cb57a4` and its table at `0x1cbb5c0`, were resident at REC.

Pass code ran from `0x520000` under this MPU model without an abort, in a session where stock had set its regions. That supports execution permission there **in the model only**. It is not a measured camera fact.

## Working memory is now separate

Effects' temporary data comes from stock's resource manager (`X100T_MEMORY_LEASE.md`). That removes Halation's 503 KB from any fixed range and resolves its collision with the film adapter's menu data. **It does nothing for code.** The pass code and tables still sit in scratch at `0x5a0000`, inside the only remaining candidate, and that placement is not a claim of safety. A lease is unsuitable for code by design: it lasts one pass.

## Candidate

`0x4d0000`–`0x600000` (1,216 KiB) passed the sentinel in 13 languages and the extended session. It is the only candidate left, and it is still not safe. See "Static references" below. Unit 2 occupies `0x3a0000` bytes of flash and its padded load reaches `0x4d0000`, which the sentinel confirmed. This resembles X70's region B. **Candidate only:** two languages, one short session, no movie, RAW, Wi-Fi, USB, update or full menu paths, and nothing on hardware.

## Static references

`reports/region_refs.py` scanned stock for values inside `0x4d0000`–`0x600000`:

| Kind | Count | Reading |
|---|---|---|
| movw/movt pairs and PC literals | 107 | 52 compared with a variable, as numbers. The rest are odd-valued IDs passed as arguments or stored. None is dereferenced in the pattern tested |
| Data words | 5,426 | 609 distinct. 3,584 are one value, `0x58ea00`, in a table at `0x678804`. Many page-aligned values are `0x40xxxxxx`, which look like floating-point high words |

No stock pointer into the region was found (Inferred). This scan cannot see computed addresses, allocator results or addresses from data files, so **allocator ownership stays UNKNOWN**. The `0x58ea00` table is unexplained.

## Allocator ownership

`0x4d0000`–`0x600000` sits in the gap between load units: unit 2 ends at `0x4d0000` padded, and the next starts at `0x640000`.

| Stock allocator | Range | Overlaps the candidate? |
|---|---|---|
| Image-resource manager | From `0x039c4000` (all banks) | No |
| Heap | `0xdd2b00`–`0xf52b00` | No |
| Language fonts | Observed from `0x6e0000` | No, in 13 languages |

So the two known allocators do not cover it. That says nothing about unknown ones, computed addresses or later modes. **This does not select the range.** Bryce asked not to select it prematurely, and being unclaimed is not ownership. No stock mechanism grants it to anyone. A proper code location would need one that does, and none has been found.

## Independent agreement

Jake's generated target `targets/x100t-111.json` (private source) lists `0x4d0000` size `0x130000` and `0x7c0000` size `0x80000`, marked "strict cold boot through REC; later modes unobserved", with BSS clears `0xbde520..0xf52b00` and `0x1526160..0x19758c0`. Its first range equals our candidate. This is agreement between two emulator-based methods, not proof. `research/mod-region.md:717` also shows X100T recording reservations across `0x039c4000..0x1ff4aa60` (451.4 MiB), so large buffers need a stock lease.

## Requirements

| Requirement | Status |
|---|---|
| Region outside initialized stock data | PASS for `0x4c4000`–`0x600000` by load map |
| Unused in all firmware paths | UNKNOWN |
| Not claimed by a runtime allocator | UNKNOWN |
| MPU permits execution there | UNKNOWN. The loader's region 0 allows it, but stock arms what look like no-access guard windows in regions 5 to 7 at runtime (`0x8a0700`, `0x9dc8fc`) |
| Survives overlay changes | UNKNOWN. Guards cover overlay ranges during loading |
| Same in every language | UNKNOWN for `0x4d0000`–`0x600000`: 13 languages tested, others not. **FAIL for `0x7c0000`–`0x840000`** |
| No DMA target overlaps it | UNKNOWN |
| Cache behavior with code writes | UNKNOWN |
| Confirmed on hardware | UNKNOWN, and not attempted |

## Next

1. Extend the sentinel to the remaining languages, movie, RAW and failed card writes.
2. Add MMIO-derived DMA destinations to the check.
3. List the recording buffer manager's reservations, following `research/mod-region.md`.
4. List every DMA destination seen in MMIO traces.

## Nested menus, 2026-11-05

**NO SAFE REGION VERIFIED.** This milestone did not change where code lives, and it did not select `0x4d0000`–`0x600000`. Code grew to 222,592 bytes, still in scratch at `0x5a0000`, which is not a safe location.

New hooks raise the patched-code surface. The row draw `0x19ebfe0` is in overlay bank 0; the effect hooks are in bank 2. The three banks in `sd-boot.json` occupy separate address ranges, so one bank cannot replace another's code at those addresses (static fact). All seven menu hook words were intact at the end of a run with two shots and playback (`reports/nested-final/play3`).

A reload of a bank from flash would still remove a patch. It was not seen, but movie, Wi-Fi and USB were not run. I-cache coherence for patched words is Unknown: the emulator has no cache. Working data leases do not help any of this.

## C1–C7, 2026-11-05

**NO SAFE REGION VERIFIED.** Persistent settings do not establish a boot mechanism. Code is 227,520 bytes, still in scratch at `0x5a0000`, and `0x4d0000`–`0x600000` remains unselected.

This adds five patched stock entries: `0x8b46ec`, `0x107f4a4`, `0x107f5c0`, `0x107e634` and `0x107e670`, all in the resident unit, not an overlay bank. Each checks the stock word first. All hook words were intact at the end of each run that recorded them.

A profile copy reaches stock's custom block write, so a test save writes the emulated NAND. That is stock's own path. The mod adds no NAND writes. On a camera a hook failure in this path would touch persistent settings, which is one more reason physical testing stays NOT READY.

The English-media host crash recurred after a long session: a host fault, cause unknown. Sessions were shortened to avoid it.

## Film display, recipes and card films, 2026-11-06

**NO SAFE REGION VERIFIED.** Code is 244,384 bytes in scratch at `0x5a0000`, not a safe location. Card films add 464 bytes of table to the adapter at `0x4d0000`.

New hooks: `0x19ec264`, `0x19eac58`, `0x19eae0c`, `0x19eb17c`, and two per status film chain, all in overlay bank 0. Chains are recognized from stock words at install. Menu hook words stayed intact at the end of each run that recorded them; the chain sites are not in that record.

Sentinel sessions added (`reports/boot/sent-raw`, `sent-full`): RAW+JPEG, and a shot on a full card, each to auto power-off. No writes in `0x4d0000`–`0x600000` or `0x7c0000`–`0x840000`. The MMIO watch saw 38 and 6 values inside those ranges, not classified. Zero observed writes is not proof, and the range stays unselected. Movie, Wi-Fi and USB remain unrun.

Card data now reaches parsers running in scratch. Bounds are enforced by size-limited reads and token limits, but this code has only seen the test files listed in `X100T_FILM_EDITOR_CONTRACTS.md`.

## MMIO values in the sentinel sessions, 2026-11-06

`sent-raw` and `sent-full` listed 38 distinct register and value pairs inside the watched ranges. Read from `sentinel.json` in each directory; this is value inspection, not a device study.

| Class | Pairs | Registers |
|---|---|---|
| 4 KB aligned, so could be an address | 7 | `0xfff19508`, `0xfff4413c`, `0xfff44324`, `0xfff4533c`, `0xfffb30e4`, `0xfffb3124`, `0xfffb3154` |
| Low bits set, packed-field shape | 31 | `0xfff14xxx`, `0xfff18x04`, `0xfff4xxxx` and others |

Verified: the seven aligned pairs are the seven already listed for `ext2`, with the same values, so these sessions added none. Inferred: the other 31 are packed fields, from their shape alone. Unknown: what any of the seven do. `0xfff4533c = 0x5a0000` and `0xfff4413c = 0x540000` fall inside the candidate, and `0x5a0000` is where effects code sits now. No sentinel changed, but an unmodeled device could still treat these as addresses, so **no DMA target overlaps stays UNKNOWN**. This does not select a region.

## Manual ISO, 2026-11-06

| Item | Value |
|---|---|
| Effects code before | 262,432 bytes at `0x5a0000`, experimental scratch placement |
| After | 264,096 bytes, +1,664, of the 327,680 allowed in that scratch span |
| New state | 64 bytes at STATE `+0x2000`: result and diagnostics |
| Recipe record | Still 24 bytes |
| Hooks | None added or changed |
| Stock routines newly called | `0x91530c`, `0x8a9bb8`, `0x8a2c7c`, `0x914878`, plus `0x107de90` again for ISO |

Emulator traces put thunks at `0x580000` and a ring at `0x590000`. One early ring ran to `0x610000` and overwrote live memory in an emulated run, corrupting that run's screens. It was bounded to `0x5d0000` and those runs were discarded. Scratch use there is investigation only.

Nothing here selects a region. **NO SAFE REGION VERIFIED.**

## Milestone 08, 2026-11-10

| Item | Value |
|---|---|
| Effects code before | 264,096 bytes at `0x5a0000`, experimental scratch placement |
| After | 267,200 bytes, +3,104 |
| Recipe records | 7 × 36 bytes at STATE `+0x2100`, moved from `+0xee0` (24-byte records) |
| New state | Preset readback, 36 bytes at `+0x2040` |
| Rollback buffer | 48 × 4 bytes, static in the code image |
| Hooks | None added or changed |

Investigation tracers still use `0x580000` to `0x5d0000` in emulated runs of unmodified stock. **NO SAFE REGION VERIFIED.**

## Milestone 09, 2026-11-10

| Item | Value |
|---|---|
| Effects code before | 267,200 bytes at `0x5a0000`, experimental scratch placement |
| After | 268,640 bytes, +1,440: `stock_choices` and EV validation, including the table of dedicated field names |
| Remaining of the 327,680-byte allocation | 59,040 bytes |
| Image | SHA-256 `53a9fc1d468d6a4a…`, identical with and without the fault points compiled out |
| Recipe record | Still 36 bytes; the padding byte now holds `retained_choices` |
| Fault builds | 266,656 to 268,928 bytes; simulation only, never camera builds |
| Hooks | None added or changed |
| New RAM | None. Parser stack: `previous[6]` integers in `stock_choices_entries` |

**NO SAFE REGION VERIFIED.**

## Milestone 10, 2026-11-10

**NO SAFE REGION VERIFIED.** Details: `X100T_EXECUTABLE_MEMORY_FORENSICS.md`, `X100T_DMA_AND_CACHE_RESEARCH.md`, `X100T_CODE_SIZE_AUDIT.md`.

| Item | Value |
|---|---|
| Image | 270,016 bytes at `0x5a0000` (was 268,640): 66,464 code and constants, 203,520 zero buffers, 12 data |
| Card films at capacity 16 | Adapter 5,420 bytes (4,028 at 4); image 270,048 |
| New STATE use | Discovery report `+0x2200` (240 bytes at 16 cards), tile icons `+0x2300` (64 words); `+0xa40` and `+0xf88` no longer used |
| Seven address-like register values | All resolved as packed fields or bit masks, written by `0x97e034` and kernel code (INFERRED) |
| MPU | Only the overlay guard routines `0x8a0700`/`0x8a0724` change regions at runtime; nothing in stock code sets XN on the candidate |
| DMA | Emulator maps all RAM for DMA; ownership UNKNOWN |

## Milestone 11, 2026-11-11

**NO SAFE REGION VERIFIED.** Image unchanged in size: 270,016 bytes (66,464 code, 203,520 zero buffers). No buffer moved: lease contract allows per-pass scratch only (43,008 bytes), and moving it would not lower RAM use (`X100T_M11_MEMORY_OPTIMIZATION.md`). A smaller image would not establish a safe region.

## Milestone 12, 2026-11-11

**NO SAFE REGION VERIFIED.** Image 270,016 bytes at four card films and 270,048 at sixteen; 57,632 bytes of the 327,680-byte allocation free at sixteen. No buffer moved and no table changed (`X100T_M12_EFFECT_TABLE_ANALYSIS.md`): rebuilding every cache per pass would cost about 31 M guest instructions (4.8 %) and could exceed the Halation lease's head-room. Icon records stay 1,260 bytes each. Nothing here bears on physical memory safety.

Later on 2026-11-11: sixteen card films became the emulator-only default. Adapter 5,420 bytes in the `0x4d0000` region (4,028 at four); effects image 270,048 bytes. **NO SAFE REGION VERIFIED**; the default change has no bearing on physical memory safety.

## Milestone 13, 2026-11-11

**NO SAFE REGION VERIFIED.** Boot/memory/DMA/MPU/cache evidence consolidated (`X100T_M13_*`). The candidate execution range `0x4d0000`–`0x640000` has no stock XN and no modeled-device write, but its DMA ownership and the hardware MPU/cache state are UNKNOWN; the emulator models no cache, so stale-line behavior cannot appear. Mod memory: 66.5 KB of code must be executable; ~191 KB is relocatable working memory (conceptual separated layout in `X100T_M13_MOD_MEMORY_LAYOUT.md`, not implemented). No region is classified safe.

## Milestone 14, 2026-11-11

**NO SAFE REGION VERIFIED.** Offline close-out (`X100T_M14_*`). Candidate `0x4d0000`–`0x640000`: no firmware clear/copy loop, constructed pointer, allocator reach or overlay occupancy into it (all with passing negative controls, `tests/test_m14_controls.py`). Exact mod composition `.text` 66,480 / `.data` 12 / `.bss` 203,520. NAND DMA destination is caller-supplied (POSSIBLE candidate destination, bounded ≤62 KiB/32-align; none observed); SD/imaging masters UNKNOWN. Temporal verdict: NO CONFLICT IN ANALYZED MAIN-FIRMWARE PATHS — not SAFE. Nothing here lowers the candidate's physical-safety class.

## Milestone 15, 2026-11-11

**NO SAFE REGION VERIFIED.** Effective-address provenance (`X100T_M15_*`): 0 of 89,492 resolved bases reach the candidate; 197,476 unresolved (register-indexed/loaded) remain UNKNOWN. Allocator inventory NOT closed. SD DMA and NAND DMA destinations are caller-supplied (POSSIBLE candidate destinations, none observed); SD/storage DMA uses the uncached alias for coherency. Imaging DMA UNKNOWN. Candidate stays NO CONFLICT IN ANALYZED MAIN-FIRMWARE PATHS; cache-execution safety for mod code there is UNKNOWN (emulator has no cache).

## Milestone 16, 2026-11-11

**NO SAFE REGION VERIFIED.** Effective-address decomposition (`X100T_M16_*`): 0 of 68,065 resolved bases reach the candidate; 218,903 unresolved partitioned by 10 reasons (dominant: register-arithmetic 105,173, register-indexed 33,849). Allocator inventory NOT closed (triaged; 27 possible clusters + 2,031 unresolved-global sites UNKNOWN). SD/NAND DMA destinations caller-supplied; the `|0x40000000` alias is VERIFIED as a software transform and MPU attribute split, but physical alias identity is UNKNOWN. Executing mod code in the candidate is additionally gated by unverified instruction-cache coherency. Candidate: NO CONFLICT IN ANALYZED PATHS, not SAFE.

## Milestone 17, 2026-11-11

**NO SAFE REGION VERIFIED.** A sound CFG abstract interpreter (interval_domain.py) now proves NO_OVERLAP for 79,648 memory accesses against [0x4d0000,0x640000) using full byte-footprint + 32-bit wrap arithmetic; 0 definite OVERLAP; 1 MAY_OVERLAP (imprecision artifact at 0x9b2560, byte-scan loop pointer); 209,007 UNKNOWN. UNKNOWN is never counted safe. This is more precise than M16 (per-access safety proofs) but not smaller (UNKNOWN still dominates: loaded-pointer/argument/call-result bases). Candidate stays NO CONFLICT IN ANALYZED PATHS, not SAFE.

## Milestone 18, 2026-11-12

**NO SAFE REGION VERIFIED.** Interprocedural extension (immutable-firmware points-to + exact-return summaries) proves 80,577 memory accesses NO_OVERLAP against [0x4d0000,0x640000) (canonical 286,968 population); 0 definite OVERLAP; 3 POSSIBLE_OVERLAP (over-wide join artifacts incl. 0x9B2560, not cleared, no allow-list); 206,388 UNKNOWN dominated by loaded pointers from mutable/unknown memory (167,393 = 81%). Every NO_OVERLAP has an independently validated proof witness. UNKNOWN is never counted safe. Candidate stays NO CONFLICT IN ANALYZED PATHS, not SAFE.

2026-11-12, milestone 19: **NO SAFE REGION VERIFIED.** Fixed the M17/M18 post-indexed-access soundness gap (+1,388 accesses; corrected non-PC population 288,356). Sound result: 80,781 NO_OVERLAP against [0x4d0000,0x640000), 0 definite OVERLAP, 3 POSSIBLE_OVERLAP (0x9B2560 + two join artifacts, preserved, no allow-list), 207,572 UNKNOWN dominated by pointers loaded from mutable/unknown memory (168,183 = 81%). The write-set lens makes "no writer found ≠ immutable" explicit: DMA/interrupt/indirect writers keep mutable objects TOP, so the 81% residual is sound-UNKNOWN, not resolvable offline. Every NO_OVERLAP has an independently validated proof witness (500/500). UNKNOWN never counted safe. Candidate stays NO CONFLICT IN ANALYZED PATHS, not SAFE.

2026-11-12, milestone 20: **NO SAFE REGION VERIFIED.** An independent encoding-level memory-effect census (not derived from Capstone operands) reproduces M19's 288,356 population EXACTLY and exposes 357,570 additional candidate-relevant memory instructions M19's 8-mnemonic census never enumerated (block transfers, coprocessor, dual, signed, register-offset) — independent candidate population 645,926. Effective-address over the reconciled census (605,099 analyzed): 0 DEFINITE_OVERLAP against [0x4d0000,0x640000), 3 POSSIBLE_OVERLAP (same three, preserved, no allow-list), 86,070 NO_OVERLAP, 519,026 UNKNOWN; 40,827 Capstone-undecodable accesses carried UNKNOWN/unanalyzed. Writer-provenance taxonomy enforces "no writer found != immutable": DMA/interrupt/indirect writers keep mutable objects OPEN, so the ~86% loaded-pointer residual is sound-UNKNOWN. Witness checker v2 reconstructs from firmware bytes + independent decode (2,000/2,000 + 500/500 accepted, corruptions rejected). UNKNOWN never counted safe. Candidate stays NO CONFLICT IN ANALYZED PATHS, not SAFE.

2026-11-12, milestone 21: **NO SAFE REGION VERIFIED.** End-to-end oracle-driven effect census closes the M20 Capstone-undecodable blind spot: all 645,926 candidate-relevant instruction sites (4,966,142 one-to-many memory effects) are now classified, including the 40,827 formerly unanalyzed words (40,822 UNKNOWN + 5 proof-witnessed NO_OVERLAP). Result: 0 DEFINITE_OVERLAP against [0x4d0000,0x640000), 3 POSSIBLE_OVERLAP (same three, preserved, no allow-list), 86,059 NO_OVERLAP sites, 559,864 UNKNOWN sites. UNKNOWN rose with the fuller population — sound uncertainty (asynchronous/DMA/interrupt writers unexcluded), never classified safe. Witness checker v2: 2,000/2,000 M21 witnesses accepted (site-level, whole-instruction footprint), corruptions rejected. Candidate stays NO CONFLICT IN ANALYZED PATHS, not SAFE.

2026-11-12, milestone 22: **NO SAFE REGION VERIFIED.** Effect-level census (645,926 sites / 4,966,142 effects) confirms 0 DEFINITE_OVERLAP at EFFECT granularity against [0x4d0000,0x640000), 3 POSSIBLE_OVERLAP (same three), with full conservation (Σ effect widths == site footprint, 0 violations). DMA descriptor contents are runtime (not in image), destinations caller-supplied → candidate DMA reachability UNKNOWN/PHYSICAL-BLOCKED; candidate-range values occur 94× as literals but are masks/sizes (M14), not proven pointers. SD bit-30 = software transform, not physical alias. Cache coherency unverified (no emulator cache model). Allocator closure OPEN. Mutable points-to bounded (algebraic narrowing conservative). Effect-level witness checker: 2,000/2,000 accepted, corruptions rejected. UNKNOWN never counted safe. Candidate stays NO CONFLICT IN ANALYZED PATHS, not SAFE.

2026-11-12, milestone 23: **NO SAFE REGION VERIFIED.** Independent second-decoder cross-check confirms the oracle misses NO candidate-relevant memory form (0 CAPSTONE_MEM_ONLY over the whole corpus); census complete (BOTH_MEMORY 598,682 + ORACLE_ONLY 6,417 = 605,099). NEW mechanical result: of 94 candidate-range literal occurrences, 0 are loaded as pointers into [0x4d0000,0x640000) (93 not word-aligned so cannot be ldr-pointers; the 1 aligned is targeted by no PC-relative load) — upgrades the M14 masks/sizes claim. Write-sets bounded (TOP when unproven); DMA descriptors runtime -> candidate reachability UNKNOWN/PHYSICAL-BLOCKED; cache coherency PHYSICAL-BLOCKED; allocator OPEN. 3 MAY_OVERLAP preserved at site+effect level. UNKNOWN never counted safe. Candidate stays NO CONFLICT IN ANALYZED PATHS, not SAFE.

2026-11-12, milestone 24: **NO SAFE REGION VERIFIED.** Data-flow proof: the 94 candidate-range constants form NO pointer into [0x4d0000,0x640000) — 0 are loaded by any PC-relative load, and the 4 movw/movt sites constructing candidate-range values are each a non-pointer use (comparison constant / stored data / bitwise mask). The 6,417 ORACLE_ONLY words are 92% non-AL-condition data-as-code (oracle conservatively counts coprocessor/block forms; 0 definite). Bounded points-to resolves only immutable-firmware loads; mutable-global + DMA pointers stay UNKNOWN/PHYSICAL-BLOCKED; no UNKNOWN shrunk unsoundly. Effect split stable (0 definite, 3 MAY). Candidate stays NO CONFLICT IN ANALYZED PATHS, not SAFE.

2026-11-16, milestone 25: **NO SAFE REGION VERIFIED.** The M24 census (645,926 sites / 4,966,142 effects; 0 definite, 3 MAY) is reproduced unchanged and conserves. NEW SCOPE: boot and overlays 48/4a/4b (upstream-executable, never analysed before) add 559,940 sites with 0 definite overlap and 1 new MAY_OVERLAP (overlay4b 0x1D0E158, a literal-pool word reached by a conservative fall-through) — 4 MAY_OVERLAP in total. CORRECTED: M24's claim that no candidate pointer forms is not supported; 104 of 160 candidate-range constructions escape intraprocedural analysis (none is dereferenced on an explored path). The production oracle over-counts 21,130 coprocessor sites (conservative). Upstream fujimod's X100T reservations, units and resident space (0x1E000000) do not overlap the candidate — consistent with, not proof of, availability. DMA, interrupt, allocator, cache and alias questions unchanged (UNKNOWN / PHYSICAL-BLOCKED).

2026-11-16, milestone 26: **NO SAFE REGION VERIFIED.**

- **Sound recount** (oracle v2, CFG v2, transfer v2) with pending-witness sites counted as UNKNOWN:
  - main: 624,796 sites; NO_OVERLAP 84,147, UNKNOWN 540,649, MAY 0, DEFINITE 0;
  - boot + overlays: 558,682 sites; NO_OVERLAP 26,925, UNKNOWN 531,757, MAY 0, DEFINITE 0.
- **MAY = 0 is less information, not more safety.** The four former MAY sites are UNKNOWN and watchlisted.
- **Withdrawn claims.**
  - 5,233 NO_OVERLAP claims from M18–M25 rested on an unsound transfer function and are withdrawn.
  - AAPCS callee-saved preservation was assumed throughout. Earlier reports denied this; M26 states the assumption.
- **Candidate pointers.** 77 proven non-pointer, 83 unresolved, 0 dereferenced.
- **Open questions.** DMA, interrupt, allocator, cache and alias questions are unchanged (UNKNOWN / PHYSICAL-BLOCKED).

Details: `X100T_M26_MEMORY_SAFETY_AND_TESTS.md`.

2026-11-18, milestone 27: **NO SAFE REGION VERIFIED.**

- **Independent witness check:** 0 of 1,028 analyzer-only NO_OVERLAP upgrades can be proven without AAPCS. All stay UNKNOWN; 301 are corroborated under AAPCS.
- **New defect:** oracle v1/v2 laid out general-register LDM/STM as increment-after whatever P/U say. Oracle v3 fixes it. The control reproduced the M26 v2 census exactly, and v3 changed 0 sites, so the ledger stands (main NO 84,147 / UNKNOWN 540,649; boot+overlays NO 26,925 / UNKNOWN 531,757; 0 MAY; 0 DEFINITE).
- **New hazard input:** SD0 host `0xfff50000` (upstream a private upstream change, static claim), unexamined.
- **Upstream's mod region** [0x4D0000,0x600000) is static plus emulator evidence, not camera evidence.

Details: `X100T_M27_MEMORY_SAFETY_AND_WITNESS.md`.

2026-11-18, milestone 28: **NO SAFE REGION VERIFIED.**

- **[0x600000, 0x640000) is stock-used.**
  - A NAND language text bank is loaded there: table `0xaecfb0`, loader call `0x94e2f4 → 0x94cd3c`.
  - A pure-stock emulator boot fills all 64 pages.
  - The census showed 0 definite and 0 MAY there: the destination is a run-time table word.
- **Remaining candidate** [0x4D0000, 0x600000): unproven.
- **SD card host** is `0xfff50000` (not `0xfff44000`/`0xfff48000`).
- **No constant candidate address** is written to MMIO.
- **Held sites:** 1,028 stay UNKNOWN (184 with structurally audited callees).

Details: `X100T_M28_DMA_INVENTORY.md`, `X100T_M28_MEMORY_PROOF.md`.

2026-11-19, milestone 29: **NO SAFE REGION VERIFIED.**

- **Candidate** is formally [0x4D0000, 0x600000) (`reports/m29_tools/regions.py`).
- **[0x600000, 0x640000) is a STOCK_COVERED_HAZARD:** the NAND language bank, written by two 0x20000 DMA writes. Never call it safe.
- **Narrowed census:** 0 definite, 0 MAY. The table model shows no language row writes the candidate.
- **Still UNKNOWN:** 16 run-time NAND-reader calls, other DMA masters, 15 candidate-valued MMIO writes (13 new), 1,028 held sites, 46 unresolved values in the candidate.

Details: `X100T_M29_MEMORY_SAFETY.md`.

2026-11-19, milestone 30: **NO SAFE REGION VERIFIED.**

- **Flash→RAM:** 59 rows; 0 reach [0x4D0000, 0x600000); 14 UNKNOWN.
- **Register writes:** 15 candidate-valued, all UNKNOWN (3 field-composed geometry).
- **Scenarios:** 0 candidate writes in stock boot, photo, playback and bracket; movie, eject, language and Wi-Fi not exercised.
- **Values:** 44 UNKNOWN, 1 UNSAFE_ESCAPE, 1 proven on explored paths.
- **ABI:** 0 promotions.

Details: `X100T_M30_MEMORY_SAFETY.md`.

## Update 2026-11-19, milestone 31

- Flash→RAM: 24 sites, one category each; **0** reach [0x4D0000, 0x600000); **11 RUNTIME_UNKNOWN**. The language bank reloads on a language change, always into [0x600000, 0x640000).
- Register writes: 15, all UNKNOWN; FujiMod model semantics corroborate non-address use for 10 (not a proof).
- Scenarios: 0 writes in the watched 0xaf000 bytes during the edge photos; the harness occupies the rest of the candidate in those runs.
- Values: 1 bounded, 44 UNKNOWN, 1 UNSAFE_ESCAPE. Held sites: 1,028 UNKNOWN.

No safe region. Details: `X100T_M31_FLASH_AUDIT.md`, `X100T_M31_REGISTER_AUDIT.md`, `X100T_M31_POINTER_PROOF.md`, `X100T_M31_ABI_PROOF.md`.

## Update 2026-11-19, milestone 32

- Whole candidate [0x4D0000, 0x600000) watched in stock sessions: **0 writes** in every exercised stage. DMA (patched language rows) and CPU (mod) positive controls are caught.
- Flash ledger (strict): 0 overlap; **12 UNKNOWN** (F03 added); F10 bounded. F16 ends exactly at 0x4D0000 and F19 starts at 0x640000 (run-time descriptors via `0x8A0000`).
- DMA maps 01/02 reach the candidate. 15 register writes UNKNOWN. 44 UNKNOWN values plus 1 UNSAFE_ESCAPE. 1,028 held sites.

No safe region. Details: `X100T_M32_MEMORY_SAFETY_AUDIT.md`.

## Update 2026-11-19, milestone 33

Stock-only recheck after the mod fix: 0 writes in [0x4D0000, 0x600000) and 0 on its first and last pages through boot, language change and restore; the bank reloads as before. The fix is mod code (its tables live in the mod's film-menu area inside the candidate). Nothing promoted. No safe region.

## Update 2026-11-19, milestone 34

- Flash ledger v3: 0 overlap; **10 UNKNOWN**. F16 [0x130000, 0x4D0000) and F19 [0x640000, 0x6E0000) are BOUNDED_STATIC_TABLE from the firmware section_table. Assumptions: the RAM copy is unmodified when they run, they run at boot only, and the fill is ascending. The candidate's lower edge is F16's end: zero margin.
- Register writes, values and held sites unchanged. No safe region. Details: `X100T_M34_LOADER_TABLE.md`.

## Update 2026-11-19, milestone 35

Stock sessions (main scenario set, edge-page recheck): 0 writes in [0x4D0000, 0x600000) and its guard pages. F16 and F19 still abut the candidate (static section_table entries 2 and 3). Flash, DMA, register, value and ABI results unchanged. No safe region.

## Update 2026-11-19, milestone 36

No new stock-only watch session; the M35 results stand. New static evidence: no constant-address code path stores into the section-table entries (assumption A strengthened, not proven). The NAND reader submits one request, so the block advance is in the driver (assumption C unchanged). Everything else is unchanged. No safe region. Details: `X100T_M36_MOVIE_AND_SAFETY.md`.

## Update 2026-11-21, milestone 37

No new whole-candidate stock watch; the M35 results stand. Section table (assumption A): no constant-address and no locally derived table-pointer store into [0x8A0000, 0x8A0400); one table-derived boot store lands at 0x8A0188, a structure no loader reads; 490,397 stores remain unbounded. Strengthened, not proven. Flash: the 10 unproven sites are now 7 CONDITIONAL_BOUND, 1 OBSERVED_OUTSIDE and 2 UNKNOWN, with 0 proven; F05's destination is static section_table data. Register writes, DMA, values and ABI unchanged. No safe region. Details: `X100T_M37_SAFETY.md`, `X100T_M37_SECTION_TABLE.md`, `X100T_M37_FLASH_SITES.md`.

## Update 2026-11-21, milestone 38

No new safety evidence; nothing promoted. The section table still has 490,397 stores without established bounds. Flash sites: F11 and F14 UNKNOWN, 7 CONDITIONAL_BOUND, F08 observed outside. The mod's new code lives in its existing region; it reads the pristine picker rows and writes nothing. The power-off access violation is a host fault in the native emulator, with no evidence of mod memory corruption (`X100T_M38_POWER_OFF.md`). No safe region.

## Update 2026-11-22, milestone 39

Flash: F11 CONDITIONAL_BOUND (constant destination 0x426FE000, length 0x20000; third route unreferenced); F14 UNKNOWN (function-table route, run-time destination). Ledger: 8 conditional, 1 observed outside, 1 unknown, 0 proven. Section table: the new forward flow from 16 accessor calls found 0 stores through a table pointer (not a bound; 490,397 stores still unbounded). The crash shows no evidence of mod memory corruption. Nothing promoted. No safe region. Details: `X100T_M39_FLASH_AND_SAFETY.md`.

## Update 2026-11-28, milestone 40

F14 traced: the handler for storage request `0x2C18`, the asynchronous file read. Its destination is the caller's buffer, so it stays UNKNOWN. Ledger unchanged in class: 8 conditional, 1 observed outside, 1 unknown; 0 proven. The crash's mod state at power-off shows no corruption. Upstream's NAND install evidence does not make this project's candidate region safe. No safe region.

## Update 2026-11-28, milestone 41

No memory-safety change. `uncached_alias` `0x40000000` stays inferred (upstream registry and facts agree; no cache test). Upstream a private upstream change changes the X100T spare-memory leases (core-1 cache registration); that is upstream's code and does not verify this project's candidate region. F14 UNKNOWN. No safe region.

## Update 2026-11-28, milestone 42

New host-memory fact: the emulator's translated-code buffers are 128 MiB reservations per core, committed in 4 MiB steps. The crash was a failed commit at the end, not guest memory corruption (`X100T_M42_NATIVE_EXCEPTIONS.md`). Guest-side classes unchanged: 8 conditional, 1 observed outside, 1 unknown (F14); 0 proven. `uncached_alias` stays inferred. No safe region.

## Update 2026-11-28, milestone 43

The still-pass plane is the same 4896 × 3264 buffer at every IMAGE SIZE, so a pass's bounds do not depend on the output size. Its allocation extent and owner remain inferred. The host correction now matches Unicorn's code-buffer allocation by shape (private, 128 MiB, RWX, first page committed). Guest-side classes unchanged; `uncached_alias` inferred. No safe region.

## Update 2026-11-28, milestone 44

Halation leases its working plane from stock's recording reservation (the existing lease mechanism, status 0); its tables live in the mod region, the unverified candidate region. RAW+JPEG puts the plane at `0x46a0e7f0`, so the address is not universal. The host chart and lamps routes write at `0x46a0e7c0` and in RAW+JPEG overwrite 48 bytes before the plane (emulator only). No safe region.

## Update 2026-11-28, milestone 45

- **Chart route:** now reads the plane from stock's request descriptor and writes only active bytes; the bytes outside are observed unchanged. M44's 48-byte overwrite (RAW+JPEG, emulator only) is not repeated.
- **Halation memory contract:** a 503,168-byte lease from stock's group `0x22`, held only within begin. Tables are in the unverified candidate region.
- **New read-only stock fact:** `0xd6ce34` holds stock's clock, read by the grain seed.

No safe region.

## Update 2026-11-29, milestone 46

- **Menu words written** (emulated RAM; each checked against its stock word first):
  - the tab registry copy and one availability slot;
  - two tab-count immediates;
  - three `GROUP_ROOTS` slots, written only after the table has loaded;
  - three title cases and two screen cases;
  - six call sites, for the tab icons, title grid, page value, OK choice and screen group.
- **New mod state:** `STATE + 0xae0` (tab column), `STATE + 0xb00` (page groups and titles). The M44 menu swap table at `STATE + 0x900` is no longer written.
- Everything still sits in the unverified candidate region. No safe region.

## Update 2026-11-30, milestone 47

- **Halation SIZE:** widens box radii on the same reduced planes; the lease is unchanged at 503,168 bytes.
- **Clarity:** takes 377,088 bytes from the same lease of stock group `0x22`, rewound before halation, so the pass's peak stays 503,168. It refuses (-12) when its grid exceeds the planes.
- **Recipe array:** moved from `STATE + 0x2100` to `STATE + 0x2400` (38-byte records, asserted), clear of the directory at `0x2200`.
- New mod state at `STATE + 0xb40` (clarity report). Tables (including clarity's 256-byte midtone table) stay in the unverified candidate region.

No safe region.

## Update 2026-11-30, milestone 48

- **Clarity:** same working set (377,088 bytes inside the 503,168-byte peak lease), no new allocation.
- **FILM EFFECTS RESET:**
  - new mod state at `STATE + 0xb60` (128 bytes: counters, text pairs, the saved menu state);
  - three verified word writes: the grid-draw call at `0x19aaabc`, and the shooting menu's confirmation handler slots `0x138c164` and `0x138c1d4`.
- No buffer was grown for recipe EXIF.

No safe region.

## Update 2026-11-30, milestone 49

- **Native recipe library:**
  - 1,216 bytes of parsed recipes and 420 bytes of names in the mod image (291,652 -> 298,052 bytes, still checked against STATE);
  - a 64-byte report at `STATE + 0x2600` and an 88-word plan at `STATE + 0x2640`;
  - menu data (node, 33 children, 33 records), 65 texts and one icon.
- Card reads reuse the 4,096-byte text buffer. Every index is bounded by 32.
- No new image-processing memory; the 503,168-byte lease is unchanged.
- **Capture JPEG observed contiguous** at `0x1f049ac0` (JPEG only) and `0x1edef7c0` (RAW+JPEG); its allocation is not identified.
- Upstream reports X100T mod BSS spilled into DRAM stock leaves untouched (`<private rev>`). That is upstream's claim and was not verified here.

No safe region.

## Update 2026-12-01, milestone 50

- **Mod image:** 298,052 -> 322,436 bytes (a 4,096-byte shared text buffer, file names, code). About 5 KB remain below STATE: no room for large additions.
- **Actions table:** 128 words at `STATE + 0x27c0`.
- **Card writes:** new recipe files and the SETTINGS.JSN rewrite, only from the settings tick with the store idle, verified by read-back.
- **No new image-processing memory.**
- Upstream reports a BSS spill range `0x2488000` + `0xe0000`, recorded untouched by stock through a cold boot and the menu; capture, playback, movie, HDMI and Wi-Fi are not observed there. Not verified here.

No safe region.

## Update 2026-12-01, milestone 51

- **Mod image:** 299,428 bytes, headroom 28,252 below STATE. The size comes from `-Os` on the menu, card and recipe sources; the photographic code is unchanged.
- **Enforced:** adapter, menu data, image and the 26 STATE blocks are checked at build and install (`src/x100t_dev/memory_layout.py`).
- **Allocation classes:** physically verified (none), candidate (`0x4d0000–0x600000`), stock lease (503,168 bytes, unchanged), experiment (`0x2488000`, emulator only).
- **Upstream's spill range** `0x2488000` + `0xe0000`: 0 accesses in our watches (every menu path, save, favorites, playback, RAW+JPEG, scene, power-off). Movie, burst, Wi-Fi, HDMI and real DMA timing are not observed. UNKNOWN for hardware.

No safe region.

## Update 2026-12-01, milestone 52

- **Unchanged:** film adapter 5,420 bytes, mod image 299,428 (headroom 28,252), scratch lease 503,168. Four recipe rows changed in place; the spill experiment stays off.

No safe region.

## Update 2026-12-01, milestone 53

- **Mod image:** 302,884 bytes (+3,456), headroom 24,796.
- **STATE:** to `+0x2c00`, adding `x100t_fx_manage` (512 bytes).
- **Card deletes:** only the chosen recipe file, only when no favorite references it, and only after confirmation; verified gone before the library changes. Disposable emulator cards only.

No safe region.

## Update 2026-12-02, milestone 54

- **Mod image:** 313,060 bytes (+10,176: LIGHT LEAKS code and 6,912 bytes of static tables), headroom 14,620.
- **Unchanged:** no lease, no plane copy, scratch 503,168, STATE.

No safe region.

## Update 2026-12-02, milestone 55

- **Mod image:** 313,604 bytes (+544), headroom 14,076.
- **STATE:** live values (`+0x500`) and C1-C7 recipes (`+0x2400`) grown in place; high-water unchanged.
- **Unchanged:** scratch 503,168; spill off.

No safe region.

## Update 2026-12-02, milestone 56

- **Mod image:** 320,424 bytes (+6,820), headroom 7,256.
- **Unchanged:** no plane copy, no lease, STATE high-water, scratch 503,168, spill off.

No safe region.
