# X100T M74 — settings and effects in multi-frame capture

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-10. Track C. Experimental build 4, plan-f, manual focus, face results declared for every run in this report. Runs `m74-b-*`; evidence in `reports/m74-prov/multi/burstfx-all.json`. **Status:**

* **Half-step tone holds in every multi-frame mode.**
* **The mod's effect passes run in FILM SIMULATION BKT frames.**
* **The mod's effect passes do not run in CONTINUOUS frames, by the mod's existing policy.** This is a disclosed limitation, not a fabricated success. M74 does not change the policy.

## Compatibility matrix (verified cells)

| Setting | Single | CONTINUOUS LOW | CONTINUOUS HIGH | FILM SIMULATION BKT |
|---|---|---|---|---|
| HIGHLIGHT / SHADOW half steps (stock tone tables) | verified | verified: every frame equals the single +1.5 shot (`m73-m-cl-hl+1.5`, M73) | verified: 5 of 5 frames equal the single +1.5 shot (`m74-b-g-ch-hl+1.5`) | verified: 3 of 3 frames equal the single +1.5 shot of their film (`m74-b-g-fbkt-hl+1.5`) |
| Color Chrome STRONG, FX Blue WEAK (mod pass) | verified (`m74-b-g-chrome`: 52 levels from neutral) | **not applied**: 5 of 5 frames equal the neutral single shot (`m74-b-g-cl-chrome`) | not run; same code path as LOW (below) | verified: 3 of 3 frames equal the single shot of their film with the effect (`m74-b-g-fbkt-chrome`) |
| Added films | verified | not run | not run | verified for all 20 picker films (X100T_M74_FILM_BRACKETING.md) |

Grain, halation, clarity, light leaks, MONOCHROMATIC COLOR, borders, NEGATIVE and DATE STAMP were not photographed in bursts or brackets in M74. They are applied in the same function as Color Chrome (`x100t_fx_begin`, `mod/x100t_still_effects.c`), so they follow the same rule. That is a code reading, not a photograph.

## Why CONTINUOUS frames carry no effect

`x100t_fx_begin` (plan-f, unchanged) returns before any pass when the drive word at 0xca2704 + 0x0c equals 1, and counts the frame in `FX_CONTINUOUS_SKIPS`. The source comment reads "Taylor's rule: burst frames record without passes".

* The CONTINUOUS frames skip the pass.
* FILM SIMULATION BKT frames pass through: the effect is present in all three, so each frame must have armed and run the pass once. The drive word's value in FILM SIMULATION BKT was not read, so this is inferred from the photographs, not peeked.
* Tone is not a pass. It works by choosing stock's own tone keys, which stock reads for every frame.

## Why the policy was not changed

1. **Memory ownership.** The passes need working memory: halation and clarity lease regions next to the plane (`lease_acquire`). In a burst, several planes are in flight in stock's buffers. Who owns which region during a burst is not established. The prompt authorizes no new unverified guest memory region and no new full-resolution buffer.
2. **Time.** A pass takes on the order of 10⁸–10⁹ emulated instructions per frame (NEGATIVE's about 1.1 G, M58). Bursts run at about 3 frames per second of camera time (X100T_M74_MULTIFRAME_CAPTURE.md). The camera-time cost per frame on hardware is unmeasured.
3. **Integrity.** Silently dropping the effect is a disclosure problem, not a pixel error. The frames are correct stock frames with the chosen film and tone. The user is not told that the effect is absent, so the policy is reported here, in the ledger and in the blocker database as a known limitation.

**Options for a later milestone** (none implemented):

* show the absence on the DRIVE screen or in the effect rows while CONTINUOUS is selected;
* or establish burst memory ownership, then measure the per-frame cost.

## Memory ownership in brackets

The bracket's three developments run one after another through the same begin hook. `x100t_fx_begin` acquires and releases its lease within each frame (`lease_acquire`, `lease_finish`). `m74-b-g-fbkt-chrome` completed three frames with no fault, and the runner reported no failure. No lease is held between frames. Leases were not exercised in a bracket: Color Chrome takes none.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
