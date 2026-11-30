# X100T research opportunities

*FujiMod by Jake. X100T research and development by Bryce Joles.*

2026-11-05. Ranked by how much they cut risk or duplicated work.

## Ten most useful discoveries

| # | Discovery | Branch | Path | Why |
|---|---|---|---|---|
| 1 | Real brick and SD recovery | main | `lab/xpro2-sd-boot/RECOVERY.md`, `SD-STARTUP.md` | The clearest known failure case; shows what recovery depended on |
| 2 | X100T target regions and BSS clears | main | `targets/x100t-111.json` (private source) | Agrees with our candidate, and answers BSS clearing |
| 3 | Region method and X100T reservations | main | `research/mod-region.md`, `research/cache-ram.md` | Font-bank trap, sentinel method, 451 MiB of recording reservations |
| 4 | X100T SD button evidence | main | `research/sd-boot-buttons.md` | Key table rows for command dial press and Fn1 |
| 5 | Overlay fault recovery | `origin/yasohanzo/xt30-rec-scanout` | `tools/emulator/prepare/loader_entry.md` | End-to-end method for confirming our guard-window reading |
| 6 | Dial transport | main | `emulator/testbed/body_keys.py`, `firmwares/xe2-411/bindings.md` (private source) | Likely unblocks Q |
| 7 | Still pass chain | a private branch | `lib/still-passes/README.md` (private source) | Solves retries and RAW+JPEG cases we had not reached |
| 8 | Core-1 ownership rule | a private branch | `lib/core1-job/README.md` (private source) | Prevents a real class of race |
| 9 | Grain with camera timing | a private branch | `lib/grain` (private source), `research/film-simulation/grain.md` | Only real speed data on this family |
| 10 | Stock memory leases | a private branch | `lib/record-memory/README.md` (private source) | May remove the need for a fixed large region |

## Deserves immediate attention

**Stock-managed memory leases.** Jake's `lib/record-memory` and `lib/x70-capture-arena` reserve large buffers through stock's own image-resource manager. For X100T this could change the question from "which RAM is free" to "what will stock lend us", at least for data buffers. Code placement remains a separate problem.

**The X-Pro2 lesson.** Recovery needed a working SD path and untouched calibration. Neither is shown on X100T.

## Replaces or improves our work

| Our item | Finding | Action |
|---|---|---|
| Host-side stop before encode | `still-passes` seam | Trace `metadata_begin_compression` on X100T |
| Memory census | Sentinel, now done; target file | Keep extending the sentinel |
| Q blocker | X-E2 method | Done: Q selection works with a provisional dial |
| Unknown BSS location | Target file | Trace to confirm |
| Grain ARM plan | Taylor's design | Adapt locally |
| RAW conversion blocker | X70 RAF input path exists | Assess for X100T |
| Classic Negative disclosure | RGB curves work | Follow, no value changes |

## Not found

Film Roll, any X100T camera run, any X100T ROM capture, any X100T service artifact, any X100T face-detector timing.

## Blocked on people, not code

- PR titles and states: `gh` is unavailable here.
- X100VI grain and ACROS references.
- A real X100T RAF.
