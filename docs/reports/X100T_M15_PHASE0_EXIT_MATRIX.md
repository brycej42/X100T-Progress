# X100T milestone 15: Phase 0 exit matrix

*FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Strict classification. **No operational extraction procedure designed.**

## CLOSED BY OFFLINE EVIDENCE (for the explicit supported model)

| Question (scoped) | Evidence |
|---|---|
| Do resolved CPU effective addresses (movw/movt, PC-relative, literal-pool, add/sub chains, copies, call args) reach the candidate? | **No** — 0 of 89,492 resolved bases (`X100T_M15_EFFECTIVE_ADDRESS_PROVENANCE.md`). Closed **only** for that instruction/dataflow model. |
| Do the three characterized allocator families reach the candidate? | **No** (`X100T_M15_ALLOCATOR_CLOSURE.md`). |
| Does any overlay occupy/source the candidate? | **No** (M14/M15). |
| Is the X100T SD host controller located (not imported from X70)? | **Yes** — `0xfff44000`/`0xfff48000` (`X100T_M15_SD_DMA.md`). |
| How does storage DMA achieve coherency? | **Non-cacheable alias** (bit `0x40000000`), not per-transfer maintenance (`X100T_M15_CACHE_DMA_COHERENCY.md`). |
| What are the updater's persistent-write primitives? | erase `0x94c958`, write `0x94cb28`, nand write/erase `0x9bc4a0`/`0x9bc690` (`X100T_M15_UPDATER_TRANSACTION.md`). |
| Is the `+0x200` header difference reproducible, label downgraded? | Yes (`X100T_M15_BOOT_EVIDENCE_BOUNDARY.md`). |
| Which host state differs across a checkpoint restore? | Inventoried; crash correlates with RESET-ON-RESTORE native state (`X100T_M15_HOST_CRASH_DIFFERENTIAL.md`). |

## OFFLINE WORK STILL AVAILABLE

| Question | Next analysis |
|---|---|
| Can register-indexed / loaded-pointer bases reach the candidate? | Extend dataflow to `[rn,rm]` and global-loaded pointers (197,476 residual) |
| Is the allocator inventory closable? | Classify the 2,291 mutation sites; locate task-stack bases |
| SD/imaging DMA descriptor formats and permitted intervals | Decode the descriptor builders |
| Updater verify/metadata/commit stages, A/B/journal | Static trace of the post-program stages |
| Imaging DMA masters and destinations | Decode `0xfff53000` pipeline registers |

## REQUIRES NEW PHYSICAL EVIDENCE

| Question | Why offline cannot answer |
|---|---|
| X100T boot-ROM behavior and DRAM semantics | No X100T ROM; board-set |
| Hardware-capable DMA destination sets | SoC/controller data, not in firmware |
| Physical cache behavior under code injection | Emulator has no cache; needs measured CCSIDR + hardware |
| Verified service entry/exit on X100T | Needs an X100T FF80 session |
| Verified X100T recovery / updater interruption outcome | Needs hardware or a faithful updater emulator (not available; injection BLOCKED) |
| Unmodeled physical bus masters reaching the candidate | Hardware observation |

Physical-DMA cannot be CLOSED by emulator observation; X100T boot-ROM semantics require physical/new ROM evidence. None of those is satisfied.
