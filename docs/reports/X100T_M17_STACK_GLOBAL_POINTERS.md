# X100T milestone 17: stack and global pointers

*X100T research and development by Bryce Joles.*

2026-11-11. The M16 loaded-pointer class (19,241) and stack/global bases. **No camera.**

## Stack

The analyzer distinguishes the **address** of a stack slot (sp/fp-relative, derivable) from a **pointer value stored in** a stack slot (reloaded as TOP — no stack-slot content modelling). So a spilled-then-reloaded pointer is UNKNOWN unless it was an immediate the lattice tracked within the block. Stack-base accesses (`[sp,#imm]`, `[fp,#-imm]`) are sp/fp-relative; since sp/fp are not pinned to a concrete value, they classify UNKNOWN (never falsely NO_OVERLAP).

## Globals and multi-hop

A pointer **loaded from memory** (`ldr rb,[rn,#imm]`) becomes TOP — the content of the global is not modelled, so multi-hop chains (global → struct → pointer → field) are UNKNOWN. This is the dominant UNKNOWN contributor and is sound: the loaded value is genuinely unknown without points-to analysis. A provenance-edge graph for these hops is OFFLINE-REMAINING.

## Loaded-storage address vs loaded pointer value (control)

`test_fixture_unknown_base_stays_unknown`: `ldr r4,[r5]; str r1,[r4]` — r4 is a pointer **loaded from** `[r5]`, so the store base is UNKNOWN, not confused with the address `r5`. The analyzer does not treat a load-address as the loaded-value.

## Status

Loaded-pointer / multi-hop global resolution: **UNKNOWN**, soundly; a points-to pass is OFFLINE-REMAINING.
