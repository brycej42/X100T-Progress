# X100T M78 — source provenance (§45)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-11. Every external component used in M78, what was copied or built, and the permission basis.

**Local use vs redistribution.** Local use rests on the owner-authorized repository access of M77, extended to all later milestones. Redistribution is a separate question: nothing in M78 establishes redistribution rights for the private upstream repository sources.

## 1. Summary

* **One upstream engine is copied into the mod:** `lib/tone-effects` (VIGNETTE), unchanged. It is a direct copy, not independently developed code.
* **Candidate emulators 6-8** are local builds of FujiMod `4ecd0dcc` with local patches P12, P13 and P14. They are kept outside the workspace (`m59-experimental/m78/pkg6-8`) and not redistributed.
* **Read only, nothing copied into the mod:** SMOOTH SKIN, lib/grain, a private upstream change and a private upstream change.
* **Ours:** the rename-unchanged rule, the VIGNETTE integration, the runner options and all measurement tools.

## 2. Components

### 2.1 VIGNETTE engine (copied unchanged)

* **Source:** a private upstream change (draft, tomasrotger), head `4a9cc2f66fc6048672c73ab6c757d8403f0b5c8f`, base `<private rev>`.
* **Paths:** `decomp/mods/lib/tone-effects/{tone_fx.c, tone_run.S, include/x70_tone_fx.h, tests/*}`.
* **Authors** (`git shortlog`): Taylor Chapman (library, `<private rev>`, `<private rev>`), Jake Teton-Landis, Marian Mularski (MariMul), justjake (VIGNETTE port `8b62b04f`, `d109d8af`; ring dither `4a9cc2f6`).
* **License:** none at that revision. Permission is local use; redistribution is **not established**.
* **Hash:** `adapted/upstream-m78/tone-effects/SHA256SUMS` (`tone_fx.c` `31eab7a2…`).
* **Destination:** `adapted/upstream-m78/tone-effects`. No local modification.
* **X100T glue (ours):** `vignette()` in `mod/x100t_still_effects.c`, `FX_VIGNETTE_VALUE` in `mod/x100t_fx_settings.{h,c}`, build lines in `src/x100t_dev/still_effects.py`.
* **Tests:** `tests/test_m78_vignette.py`.

### 2.2 Candidate builds 6, 7 and 8 (built)

* **Source:** justjake/fujimod `4ecd0dcc63c47dd1249c8b021db488aa3cf725a7`, crate `bindings/python/module`, by FujiMod contributors.
* **License:** GPL-2.0-only. Local unmodified build plus local patches; the GPL source obligations apply if one is ever distributed.
* **Package hashes:**
  * build 6: `3f525c07…`
  * build 7: `ca2cc4d0…`
  * build 8: `859c0923…`
* **Destination:** `m59-experimental/m78/pkg6`, `pkg7` and `pkg8`.
* **Patches:**
  * P12, as build 5;
  * P13: overlay `audio_input_profile` removed;
  * P14: `phone`/`capability_reply` through `open_camera`, 182 lines.
* **Registered in `loader.BUILDS`** as opt-in.
* **Tests:** `experimental/m63_loader/test_loader.py`.

### 2.3 libfuji Init Command Request (data only)

* **Source:** libfuji by Daniel Cook, MIT license.
* **What was used:** the request layout, 82 bytes, as synthetic data in `reports/m78-prov/network/phone.json`.
* **Nothing else:** no code was copied, and the phone was never reached.

### 2.4 Read only (nothing copied into the mod)

| Source | Revision | Use | Retrieved to |
|---|---|---|---|
| the private upstream repository `lib/smooth-skin` (private source) | `<private rev>` | measured cost (X100T_M78_SMOOTH_SKIN.md) | scratchpad objects only |
| the private upstream repository `lib/grain` (private source), `film-grain` | `<private rev>` | desk analysis | none |
| a private upstream change (itsties) | `e0374fc1560b` | compare only | `upstream-m78-src/pr2678-e0374fc1.diff` |
| a private upstream change (tho160) | `e88948eeade0` | NR addresses | `upstream-m78-src/pr2100-noise-reduction-port.md` |
| fujimod origin/main | `22341bb0ac7b5ba35255578e6ea1aa89f315f2b8` | overlay check | none |

## 3. Retrieval

* All retrieval was read-only partial-clone fetches into `upstream-m77/the private upstream repository` and `upstream-m77/fujimod`, as authorized.
* Nothing was posted, pushed, opened or commented, and no contributor was contacted.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
