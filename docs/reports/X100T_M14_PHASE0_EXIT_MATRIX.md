# X100T milestone 14: Phase 0 exit matrix

*FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Every major remaining question in exactly one bucket. **No operational extraction procedure is designed.**

## OFFLINE CLOSED (answered from current artifacts)

| Question (scoped) | Evidence |
|---|---|
| Do any firmware startup clear/copy loops initialize the candidate `0x4d0000`–`0x640000`? | **No** — 1,341 store loops mapped; none targets it; two large zero ranges are above it (`X100T_M14_STARTUP_INITIALIZATION.md`). |
| Is any constructed (movw/movt) pointer an address into the candidate? | **No** — the 10 numeric hits are comparison bounds, offsets, masks and stored data, none a memory base. |
| Can any known allocator reach the candidate? | **No** — heap, resource manager and lease all base above `0x640000` and grow away (`X100T_M14_ALLOCATOR_AND_POOL_CONTRACTS.md`). |
| Does any overlay occupy or source memory from the candidate? | **No** — arena and banks are at `0x1980000`+ (`X100T_M14_OVERLAY_AND_LOADABLE_MODULE_LIFETIMES.md`). |
| Is the NAND DMA descriptor path characterized? | **Yes** — controller `0xfff52000`, aperture `0xfff52400`, state table `0xc9fe58`, channels 0–1, caller-supplied destination bounded ≤62 KiB/32-align (`X100T_M14_NAND_DMA.md`). |
| Is the `+0x200` header difference real, and is the "DRAM parameter" label proven? | Bytes differ (reproduced); label **downgraded** — X100T semantics unverified (`X100T_M14_BOOT_HEADER_EVIDENCE.md`). |
| Are destructive service operations separated from read paths? | **Yes** — `0x28`/`0x31`/`0x61` excluded; even read handlers are address-validated and session-gated (`X100T_M14_FF80_SIDE_EFFECT_AUDIT.md`). |
| Exact mod memory composition? | `.text` 66,480, `.data` 12, `.bss` 203,520 (`X100T_M14_MOD_MEMORY_REQUIREMENTS.md`). |

## OFFLINE WORK REMAINS (answerable by more static/emulator analysis)

| Question | Next analysis |
|---|---|
| Runtime-derived (register-computed) destinations into the candidate | Dataflow/taint over store bases, not just movw/movt literals |
| SD and JPEG/imaging DMA descriptor formats | Static trace of the SDHCI and imaging descriptor builders |
| Complete allocator inventory (stacks, fixed-block pools) | Enumerate pool-init signatures; locate task-stack bases |
| Update transaction semantics (first mutation, erase/write/commit) | Static trace of the updater write path + offline failure injection on synthetic NAND |
| BSS-clear loops located precisely in code | Match the two zero ranges to their clearing routines |
| Per-transfer cache maintenance around NAND/SD/imaging DMA | Isolate clean/invalidate calls bracketing each transfer |

## REQUIRES NEW PHYSICAL EVIDENCE (unobtainable from current artifacts)

| Question | Why unobtainable offline |
|---|---|
| Exact X100T boot-ROM behavior | No X100T ROM exists; cannot be derived from main firmware |
| Board-specific DRAM initialization (the `+0x200` meaning) | Set by the ROM/board; not in the DAT's consuming code |
| Physical DMA masters not represented in firmware/emulator | Sensor/display/codec engines are hardware; no descriptors in the image |
| Physical cache behavior under runtime code injection | Emulator has no cache model; needs measured CCSIDR + hardware run |
| Verified service entry/exit behavior on X100T | No X100T FF80 session; exit unreviewed |
| Verified X100T recovery | No X100T ROM/SD recovery demonstrated; fffw ffre is abandoned and not X100T |

No operational extraction procedure is given for any physical-evidence item; only the evidence prerequisites appear (`X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md`).
