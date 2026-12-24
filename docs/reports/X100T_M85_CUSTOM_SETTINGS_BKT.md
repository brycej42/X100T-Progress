# X100T M85 — B-27 development identity and CUSTOM SETTINGS BKT

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-19. **B-27 stays OPEN (narrowed). CUSTOM SETTINGS BKT is BLOCKED (B-27) and not implemented: the prompt allows it only after B-27 is
solved.** Approved emulator, proposed default build, read-only probes (`reports/m85_tools/b27_runs.py`; summary
`reports/m85-prov/b27/summary.json`).

## 1. Probes

Every run used the same camera-side scene (`--film-scene 1`), the declared empty face result (`--face-empty`) and a
card budget. Two read-only recorders ran in each:

* `CALLS` on the mod's still-pass begin hook (stock 0x1cb57a4) and on stock's setting getter 0x1a02598;
* `WATCH` on the bracket slots (0xca2d80–0xca2d98), or on the whole input-settings block 0xca2704–0xca3000 (`block`).

`scan_run.py SEQ=1` wrote every call in order with its virtual tick (`call-sequence.json`).

| Run | JPEGs | Film tags (MakerNote 0x1401) | Stock still-pass entries |
|---|---:|---|---:|
| single | 1 | ASTIA 0x120 | 3 |
| singles (three presses) | 3 | 0x120 ×3 | 9 |
| distinct FILM SIM BKT | 3 | PROVIA 0x0, Velvia 0x200, ASTIA 0x120 | 9 |
| identical (slots 2 and 3 set to PROVIA through the menu) | 3 | 0x0 ×3 | 9 |
| brackets (two presses) | 6 | 0x0, 0x200, 0x120, 0x0, 0x200, 0x120 | 18 |
| block (distinct, whole settings block watched) | 3 | 0x0, 0x200, 0x120 | 9 |

## 2. Findings (VERIFIED (emulator, passive))

1. **Three stock still-pass entries per JPEG, in every workflow.** The ratio is exactly 3.0 in all six runs.
2. **The entries carry no identifier.** All 54 entries have the same arguments: r0 0x18cd614, r1 0x18, r2 0, r3
   0x5a0010, return 0x982028 (task 27).
3. **Inside a bracket, developments interleave.** Grouped by the long gaps (~9 M ticks), a press's nine entries fall
   2 / 3 / 3 / 1, not 3 / 3 / 3. So entry order alone cannot assign an entry to a development, and dividing an entry
   count by three is not a proven per-development index.
4. **During development, nothing reads the bracket slots.** Within the slot words, only 0xca2d80 (the drive mode) is
   read, by two UI pollers: FUN_0103cea4 (0x103cf68, the auto-review timer) and FUN_0104f3e8 (0x104f3f8, a REC-state
   poll). **Nothing writes the current film word 0xca2710** during the press. So stock gives each development its film
   from a copy made before the press, outside 0xca2704–0xca3000. That copy is not located.
5. **No stale series state.** Two repeated brackets reproduce the same film order. Three repeated singles keep the
   single film.
6. **JPEG order equals slot order** in these runs. That is an observation of output order. It does not show effect
   processing order (finding 3), and none is assumed.

The uncached-alias watch failed and is preserved (`m59-experimental/m85/attempts/b27-alias-unmapped`). The watch takes
physical spans, which already cover every alias.

## 3. Upstream a private upstream change (X70, merged 2026-12-18, 97fe57c6)

On the X70, a private upstream change keys each custom-bracket frame by the series' still-run count, reset when the drive prepares its
clones. It replaced keying by the plane address, which failed because frames share two planes. This is a bounded index
from a lifecycle event. **Its X100T counterpart is not located:** the clone-preparation reset and a one-per-development
still-run start would both need identification. The X100T's three interleaved pass entries per JPEG are not that
event. Reference only.

## 4. Not exercised

Continuous and aborted brackets with these probes; ISO and WB BKT with these probes; the full lifecycle chain (shutter →
acquisition → … → series completion) as named events. The prompt's lifecycle trace is therefore **incomplete**.

## 5. Unblock condition (updated in the blocker database)

Locate the per-development film copy, or a one-per-development lifecycle event and its series reset, and prove it on
distinct, identical, repeated, continuous and aborted brackets.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
