# X100T milestone 31: the 46 candidate values (Gate 4)

*X100T research and development by Bryce Joles. Analyzers: M26 `pointer_scope_ip`, M27 independent witness checker (this project).*

2026-11-19. **No camera.** Source record: `reports/m30-prov/values_46.json` (unchanged).

| Status | Count | Values |
|---|---|---|
| PROVEN_NON_POINTER_EXPLORED (bounded) | 1 | `0x1da5478` holds 0x50f204 (overlay4b): every explored path closes at depth 8 within 40,000 states (66 used): 1 compare, 7 callee passes |
| UNKNOWN | 44 | unchanged from M30 |
| UNSAFE_ESCAPE | 1 | `0x10BB480` holds 0x5c3a41 ("A:\"), the address of its stack slot escapes (ADDRESS_ESCAPE) |

"PROVEN_NON_POINTER_EXPLORED" means only this: **in the explored paths** within those bounds, the value is never dereferenced. Paths beyond the bound, aliasing through memory, and indirect calls are not covered. The report does not claim that no pointer can form.

## Negative tests (M31)

| Test | What would fail without the check |
|---|---|
| `test_value_of_the_bounded_site_used_as_an_address_is_an_overlap` | The bounded value 0x50f204, built into r1 with movw/movt and loaded through `ldr r0, [r1]`, is VERIFIED_OVERLAP. The classification depends on the use, not on the value. |
| `test_stack_slot_escape_without_overwrite_stays_unresolved` | The 0x10BB480 shape (the value stored to `[fp, #-0x10]`, its address passed in r0 to a call) stays UNRESOLVED. It is never promoted. |
| M30 boundary tests (unchanged) | 0x4CFFFF / 0x4D0000 / 0x5FFFFF / 0x600000 / 0x63FFFF / 0x640000 → OUTSIDE / RETAINED / RETAINED / HAZARD / HAZARD / OUTSIDE |

## Not done in M31

The following remain open for M32:

- global store-to-load matching for the 44;
- indirect-call target sets;
- interrupt-time readers.

No status changed in M31.
