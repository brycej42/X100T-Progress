# X100T M68 — why HALATION and CLARITY get no memory in RAW CONVERSION

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. Track A of M68. Experimental emulator only; no camera. A **diagnostic** build
(`X100T_DIAGNOSTIC_LEASE`, plan `reports/m68-prov/plan-lease`, code 307,676 bytes) added a read-only survey of the
record group at the lease request. The default build does not contain it (byte-identical to M67,
X100T_M68_MEMORY_ACCOUNTING.md). Runs: `m59-experimental/m60/qual68l/` (`m68-l-r-halation`, `m68-l-r-clarity`,
`m68-l-c-halation`), survey peeked at `x100t_lease_survey` (0x5de920, 0xc4 bytes).

## The lease

HALATION and CLARITY need a scratch plane. `lease_acquire` (`mod/x100t_still_effects.c`) asks Jake's
`x70_record_memory_reserve` for a free slot of record group 0x22 (limits 0x039c4000–0x20000000) that overlaps neither
the picture plane nor the output. Status 1 means "no eligible slot, or the group's semaphore busy"; the survey separates
the two.

## Survey

| | shot with HALATION (m68-l-c-halation, call 1) | conversion with HALATION or CLARITY (every conversion call) |
|---|---|---|
| status | 0 (granted) | **1** |
| group selected / handle | 0 / 133 | 9 / 145 |
| slots in the group | 90 | **1** |
| slots reserved | 6 | **1 (the only slot)** |
| referenced, no extent, outside limits | 0, 0, 0 | 0, 0, 0 |
| overlapping plane / output / overlap record | 0 / 0 / 0 | 0 / 0 / 0 |
| eligible | **84** | **0** |
| lease | 0x12857120, 0x25a320 bytes | none |
| forbidden plane | 0x06a0e7f0–0x088d5ff0 | 0x0b552280–0x0d3cd280 |
| first slot | 0x12857120 (0x25a320) | **0x0d5386c0 (0xbc2f60 = 12.3 MB)** |

In a conversion the group holds one slot, and it is reserved. The conversion's output buffer (request +0xac,
0x4d54a100, cached alias 0x0d54a100) lies inside it. The status is therefore the slot reason, not a busy semaphore.
The survey ran before `fx_memory_acquire`, and the request's own call then returned the same status.

## Conclusion

There is no free record memory in RAW CONVERSION's group. Any other memory would be a region nobody has verified, and
the brief authorizes no additional guest region and forbids bypassing the usability check. HALATION and CLARITY in a
conversion are therefore **blocked**. The pass skips them visibly (lease skips counter); the other effects still apply
(combined run). No check was weakened.

Next experiment (not done): find whether stock's conversion frees a slot later in development (for example after the
YCC stage), from a write watch on the group's reservation table during a conversion. A slot proven free there would
be the verified scratch.

NO CAMERA EXECUTION.
