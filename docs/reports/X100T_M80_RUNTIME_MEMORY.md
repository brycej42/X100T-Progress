# X100T M80 — runtime memory (Track G)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-15. Approved emulator, approved runner, `--native`. Every observation is read-only. **Classification: PARTIAL.** Emulator observations are not physical qualification, and nothing new was allocated.

## 1. Instrument

**The `HEAP` key.** M80 added a read-only `HEAP` drive key (`still_effects.py`). At the moment it is pressed it records:

* stock's heap break word `0xb681c8`;
* the span from the break to stock's heap limit `0xf52b00`;
* the record group 0x22 bytes;
* whether a menu is active.

**The record-memory lease.** The per-shot lease that the mod's effects already use is reported by every pass (`x100t_fx` words: lease status, address, bytes).

**What "largest contiguous" means here.** No allocator instrumentation can yet measure the largest contiguous allocation that *stock's allocator* would grant. Two figures stand in for it:

* the break-to-limit span: contiguous, but it is stock's own growth room, not free for the mod;
* the size of the granted group 0x22 slot: contiguous and granted by stock's reserve call, the only route the mod uses.

## 2. Stage map

**Runs:**

* `m80-g-heap-l32`: L 3:2 FINE+RAW; boot, menu, shot, playback, RESIZE;
* `m80-g-heap-pb-l6524`: hooks on.

| Stage | Heap break | Break → limit span | Group 0x22 bytes | Source |
|---|---|---|---|---|
| REC idle (after boot) | `0xe16000` | 1,297,152 B | 0 | HEAP |
| Native menu open | `0xe16000` | 1,297,152 B | 0 | HEAP |
| After the shot (card written) | `0xe1b000` | 1,276,672 B | 0 | HEAP |
| Playback; PLAYBACK MENU open | `0xe1b000` | 1,276,672 B | 0 | HEAP |
| After RESIZE (3:2, completed) | `0xdf9000` | 1,415,936 B | 0 | HEAP |
| Back in playback | `0xe16000` | 1,297,152 B | 0 | HEAP |
| **Effect execution (inside the shot)** | — | — | — | **lease granted: 2,466,592 B at `0x12857120`** (`m79-v-every-strong`, every effect on; also M68) |
| RAW CONVERSION | — | — | — | **no lease**: group 0x22 holds one slot and it is reserved (M68, X100T_M68_CONVERSION_MEMORY.md) |

**Highest break observed:** `0xe1b000`, after the shot. That leaves the smallest observed span, 1,276,672 B. The break moves by 20 KiB across a shot.

**Not measured in M80:**

* half-press;
* exposure preparation;
* sensor acquisition;
* image processing;
* JPEG encoding;
* RAW serialization;
* file writing;
* continuous capture;
* film bracketing;
* shutdown.

The `HEAP` key is read between key presses, not inside the shot pipeline.

## 3. Categories

| Category | Size | Status |
|---|---|---|
| Linked image (mod) | 313,204 / 327,680 B at `0x5a0000`; headroom 14,476 B | verified (link map) |
| Resident code and constants | inside the image (text 1,367 B new in M80) | verified (link map) |
| BSS / persistent state | mod state at `0x5f0000`: 48,456 B used, 17,080 B headroom; `.state_bss` halo tables 36,168 B | verified (layout check) |
| Film adapter / menu data | `0x4d0000` 5,420 B used; `0x510000` 206,064 B used | verified (layout, emulator) |
| Stack high-water marks | — | not measured |
| Guest heap (stock) | break `0xdf9000`–`0xe1b000` in the stages above | emulator-observed |
| Allocator overhead | — | not measured |
| Temporary image buffers | stock's; the picture plane is forbidden to the lease (e.g. `0x06a0e7f0`–`0x088d5ff0`, M68) | emulator-observed |
| Effect scratch | the lease. Peak taken 503,168 B (M61, unchanged pass code) + VIGNETTE 11,528 B (M79) ≤ 514,696 B of 2,466,592 B | emulator-observed |
| DMA / other processor ownership | — | not mapped in M80 |
| Host-only allocations | none in the guest | — |

## 4. Answers

**High-water mark:**

* The highest heap break observed was `0xe1b000`, after a shot.
* Effect scratch peaks at ≤ 514,696 B inside a 2,466,592 B lease.
* Neither is a complete photographic high-water mark: the pipeline stages inside a shot were not sampled.

**Largest verified available contiguous scratch:** the record group 0x22 slot that stock's reserve call grants during a shot, **2,466,592 B**.

* Status: emulator-observed, granted, not physically qualified.
* About 1.95 MB of it is unused by the current effects.
* RAW CONVERSION has **0 B**, because there is no free slot.

**The candidate range `0x004D0000–0x00600000` remains unverified for any new allocation.**

* The mod's established regions inside it (film adapter `0x4d0000`, menu data `0x510000`, image `0x5a0000`, state `0x5f0000`) are the ones qualified in the emulator by earlier milestones. Nothing was added there.
* Upstream's spare-memory declarations (a private upstream change, a private upstream change) were not used to allocate.
* Declared, emulator-observed and physically qualified remain three separate classes.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
