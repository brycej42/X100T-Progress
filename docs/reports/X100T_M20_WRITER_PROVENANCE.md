# X100T milestone 20: writer provenance (Gate K)

*X100T research and development by Bryce Joles.*

2026-11-12. A writer-provenance taxonomy — NOT a promise to "resolve the 81%." **No camera.** Data: `reports/m20-prov/object_writer_provenance.jsonl`.

## Critical invariant

**"no writer found" != "immutable".** No mutable object is promoted to immutable because a static CPU scan found no writer. DMA / interrupt / indirect / callback / unknown physical writers are not enumerable offline, so their writer sets stay OPEN and the pointer stays TOP/UNKNOWN.

## Writer classes tracked

direct CPU store · indirect CPU store · function-call side effect · callback-mediated store · interrupt-context writer · DMA/external-master writer · initializer · copied structure · unknown writer.

## Taxonomy (M20 population)

| Label | Approx count | Status |
|---|---|---|
| IMMUTABLE_FIRMWARE_PROVEN | (read-only regions) | CLOSED under the immutable-firmware assumption + DMA caveat — the ONLY class yielding a concrete pointer |
| OPEN_UNKNOWN_WRITER | 291,531 (BASE_TOP) | OPEN — pointer from mutable RAM / loaded base; indirect+interrupt+DMA all possible |
| OPEN_BUDGET | 227,495 | OPEN — access in a capped function; base provenance not computed (see resource-caps) |
| OPEN_DMA | (whole mutable space) | OPEN by construction — PHYSICAL-BLOCKED |
| OPEN_INTERRUPT | (whole mutable space) | OPEN by construction — vectors not resolved offline |

## CLOSED_WORLD definition

CLOSED_WORLD for an object requires EVERY relevant writer class positively excluded or modeled. With DMA and interrupt writer coverage incomplete, **no mutable object reaches CLOSED_WORLD**; only read-only firmware regions are IMMUTABLE_FIRMWARE_PROVEN.

## Conclusion

The 81% (M19) / 85.77% (M20) loaded-pointer/BASE_TOP residual is NOT a precision bug to be solved: it is sound uncertainty forced by OPEN writer sets. M20 does not promise to eliminate it; any object with an unclosed DMA/interrupt/indirect writer set stays UNKNOWN.
