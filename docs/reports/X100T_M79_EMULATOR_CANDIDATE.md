# X100T M79 — emulator candidate build 9 (Track D)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-15. **Status: opt-in candidate. Not approved, not the default experimental build.** The approved emulator (`bd5b709e…`, 130,189,824 B) and builds 4-8 are unchanged; their identities are rechecked in `reports/m79-prov/baseline-verify.txt`.

## 1. Identity

| Item | Value |
|---|---|
| Source | public FujiMod `main` at `406f443da917baaaad867fd8b52cc44639883b8b` (2026-12-15 05:20 UTC), read-only clone |
| Local changes | **none** |
| Build | `m59-experimental/m79/build9.sh` in a clean shell; `cargo` release; the checkout uses `core.autocrlf=false` (a CRLF checkout corrupted the vendored Unicorn patch on the first attempt; logs `build9-1/2/3.log`) |
| Package | `m59-experimental/m79/pkg9/fujimod`; `_native.pyd` 217,196,032 B, SHA-256 `3ff7dd58cb3b8f913df5ab4a06966144986665e6b87f080b8f002ffa59c94ec4` (`reports/m79-prov/experimental/pkg9.sha256`) |
| Selection | `experimental/m63_loader/loader.py` `BUILDS['9']`, only with `X100T_EXPERIMENTAL_BUILD=9` (default stays 4) |
| License | FujiMod GPL-2.0-only; a local build for research, not redistributed |

## 2. What build 9 brings

* **B-19 resolved upstream.** Main declares `cfgdata_location` 12453704 for X100T 1.11, so the ADC keys are calibrated without P12. On build 9, unpatched, the stock menus navigate by native keys: SET-UP 2 → POWER MANAGEMENT → AUTO POWER OFF, and playback → RESIZE → CANNOT EXECUTE (`m79-a-resize-6524-b9-apooff`).
* **Modeled supply (a private upstream change and the power-cycle commits `772483562`, `96bad6ecc`, `2cf53f913`, `efb66dd1d`).** When the firmware releases the power hold, the supply drops and `Board.power_supply()` reads `"off"`. Builds 4-8 instead raise the supply-off error (`X100T_M79_B20_POWER_STATE.md` §4).
* **Virtual PC and PC AUTO SAVE (`fcc9b2175` … `bb6c73380`, `dd65c6ea9`, `8ff0437b4`, `7ffc906e7`).** Upstream's own X100T PC AUTO SAVE test passes on this tree (`X100T_M79_WIRELESS.md`).

## 3. Qualification

| Check | Result |
|---|---|
| Stock boot to REC | `m79-a-idle-rec-b9`: the same virtual ticks as build 4 at the same instruction count (322.7 M vs 323.0 M ticks at 3.19 G instructions) |
| Native keys without P12 | verified (§2) |
| Playback refusal screen | the same screen hash as build 4 (`a615e26f…`) |
| AUTO POWER OFF OFF, 530 s idle | no supply-off (`m79-a-resize-6524-b9-apooff`) |
| Stock AUTO POWER OFF on build 9 | the supply drops. An instruction-limited `Board.run` then never returns: the first run spun for 30 min. The runner now bounds TRACE slices in virtual time and checks `power_supply()` (`run.py` `modeled_supply_off`). Even so, the bounded rerun `m79-a-idle-play-b9` did not return after the screen went black and was stopped: virtual time appears to stop with the supply |
| Mod install (stage G) on build 9 | **unexercised** in M79 |
| Full approved regression on build 9 | not applicable: the approved regression uses the approved emulator only |

## 4. Recommendation

Keep build 9 opt-in. It is the better base for wireless work: it carries no local patch and includes upstream's PC AUTO SAVE and power model. Before it could replace build 4 as the experimental default:

* mod install and replay must be qualified on it;
* the runner's other loops (`WAITW`, `UNTILJPG`, `R:`) must be bounded in virtual time.

Build 5's Recommendation B stands.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
