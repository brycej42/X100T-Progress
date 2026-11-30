# X100T M45: photographic reliability (2026-11-28)

Emulator only. Runtime: fork `bd5b709e…` plus `code_buffer_commit` `1df1d8e8…`, recorded in every `run.json`. Results are in `reports/m45-prov/results.json` and `halation_oracle.json`. Runs: `reports/m45_tools/runs.py`.

## 1. Chart injection, now bounded (`src/x100t_dev/chart_route.py`)

**The defect (M44):** a fixed address (`0x46a0e7c0`). In RAW+JPEG the plane is at `0x46a0e7f0`, so the chart sat 24 px off and 48 bytes before the plane were overwritten.

**The route now:**
- reads the descriptor stock gives the pass: the primary request's packet (`0x179aea4 + 0xa0 + 0x3c`), with plane, pitch, width and height;
- refuses anything outside the verified bounds;
- writes only each row's active bytes;
- confirms, by reading only, that 64 bytes before the plane, 64 bytes after it and every row's padding are unchanged.

**Two failed attempts, kept** (`reports/m45-prov/route-attempt1/`, `route-attempt2/`):
1. At the warp, the request is still empty; the warp source then is the small preview buffer (`0x584ea80`). The route refused.
2. My "pass already begun?" check used the begin-call counter, which the thumbnail and preview encodes also advance. It refused wrongly; the check now uses the pass's own counter.

Both refused rather than wrote.

**The route now waits** in 10,000-instruction slices, reading memory only, until stock fills the request: 0.9 M instructions after the warp for JPEG-only, 1.8 M for RAW+JPEG. It refuses if the pass has begun.

| Mode | Plane | Pitch | Outside the plane | Active bytes |
|---|---|---|---|---|
| JPEG-only | `0x46a0e7c0` | 9888 | unchanged | equal to the chart |
| RAW+JPEG | `0x46a0e7f0` | 9888 | unchanged | equal to the chart |

In both, the pass's own begin log reports the same plane.

**Route equivalence:** in JPEG-only mode the new route's JPEGs are **pixel-identical** to M44's for halation STRONG WARM, Color Chrome + FX Blue STRONG, all effects, and OFF. So every M44 JPEG-only measurement stands; only M44's RAW+JPEG runs were affected.

## 2. RAW+JPEG, clean reruns (FINE+RAW, L 3:2 and S 1:1; effects OFF against all)

| Part | L 3:2 | S 1:1 |
|---|---|---|
| RAF CFA data (RAW sensor samples) | identical | identical |
| RAF CFA header (metadata) | differs | differs |
| Embedded preview (1920 × 1280) | carries the effects | carries the effects |
| Camera JPEG | carries the effects | carries the effects |

The pass runs once, on the preview encode; the JPEG encode is a recognized repeat. M44's RAW conclusion holds. The 48-byte overwrite in M44's RAW runs touched only emulated memory before the plane, and those runs are kept unchanged as historical evidence.

## 3. Grain seed

**The cause:** with a fixed starting seed, every boot's first shot repeated its pattern.

**Stock's clock:** `0xd6ce34` holds seconds since 2000. It is the only static word that differed by exactly the clock input (100,000,000 s) between two boots, and it advances: 75 at the shot after a boot at clock 0.

**The fix** (`mod/x100t_still_effects.c`):
- With no fixed seed (a camera's normal state), or with seed mode 2, the seed mixes the clock, the pass count and the stock tick.
- An explicit fixed seed (every validation run) and mode 1 behave as before.
- Each shot logs its clock (field 47).

| Check | Result |
|---|---|
| Same clock, no fixed seed | identical (the emulator is deterministic) |
| Clock 0 against clock 100,000,000 | different seed and pixels |
| Two shots, one session | different |
| Fixed seed at both clocks | identical |
| Grain OFF | unaffected by the seed path |
| M 16:9 | applies |

**Limit:** on a camera the clock differs per power-on, but that is not hardware-verified.

## 4. Halation

**Flooding is engine design, not an integration defect.** The engine's own NumPy oracle, on the chart at STRONG WARM, predicts:

| Region | Oracle | Camera JPEG |
|---|---|---|
| Black side within 95 px of the white block, dark ground | +134 | +131 |
| Same, mid ground | +131 | +129 |
| Ring 4–40 px beside the 60 px disc | +111 | +111 |
| Plain dark ground far from highlights | +24 | +23 |
| Plain mid ground | +2.4 | +2.2 |

Over the whole plane the correlation is 0.989; the difference is JPEG coding. The engine pools highlight excess with exponent 0.35, so large areas count nearly as much as small ones (`setting.c`), and light spreads up to its box radii (core 1, halo 5, red 7 cells of 16 px). Behavior is preserved.

**ULTRA and SIZE: still BLOCKED.**
- The engine defines four gains per color and fixed radii.
- An original SIZE extension could scale `halo_radius`, `red_radius` and `dark_radius` within their 1–16 cell bounds. Wider radii enlarge box passes, not the lease (the masks are at 1/16 resolution).
- That would need a new native row, which waits for M46's menu architecture. No values are invented here.

**Memory contract** (from `X100T_MEMORY_LEASE.md`, re-checked in M44/M45 run states):

| Item | Finding |
|---|---|
| Working memory | one slot of stock's image-resource group `0x22` (2,466,592 bytes at `0x12857120`), through stock's own allocator; 503,168 bytes used |
| Lifetime | acquired in begin, released before returning; never across a return to stock |
| Concurrency | stock held 5 other slots of the group during capture; the lease avoids stock's registered records and the plane and output by address |
| Run states | `lease_status` 0 and one acquire and one release per shot, in every halation run including RAW+JPEG and S 1:1 |
| Burst | the pass skips burst frames, so there is no lease |
| Failure | the lease is refused, halation is skipped, and earlier effects stay (tested M33–M35) |
| Tables | 36,168 bytes with the mod code in the candidate region `[0x4D0000, 0x600000)`: **unverified** |

**Remaining risks:**
- slots 0 and 1 being unused by stock is inferred from emulated sessions;
- group `0x22`'s stock purpose is unknown;
- movie and Wi-Fi are untested;
- the table and code placement is unverified.

Nothing was extended.

## 5. Camera-side film reference scene

**The scene:** `test_chart.film_scene` (720 × 480): 12 gray steps, a ramp, the chart's 18 colors (skin, neutrals, saturated), gratings and bright discs. It enters through the emulated sensor's scene input (`two_boot.second_boot` → `board.set_scene_rgb`), **before** the film simulation, at brightness 0.67, with effects OFF.

| Film (confirmed at the shot) | Mean difference from PROVIA |
|---|---|
| Velvia | 4.08 |
| ASTIA | 2.87 |
| ETERNA | 12.08 |
| CLASSIC Neg. | 10.59 |
| ACROS | 15.22 |
| Card film 200 | identical to ETERNA |

The comparison image is `reports/m45-prov/images/films-camera-scene.png`.

**Limit:** the emulated still model uses borrowed X-E2 sensor data, so this shows the films differing as their tables direct, not X100T or X100VI color accuracy.

## 6. Color Chrome

Unchanged algorithms. The bounded route reproduces M44's outputs pixel for pixel, so M44's measurements stand: saturation-proportional depth, hue held, neutrals unchanged; FX Blue on the blue family only.
