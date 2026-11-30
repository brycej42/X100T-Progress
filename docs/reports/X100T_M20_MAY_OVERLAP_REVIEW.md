# X100T milestone 20: MAY_OVERLAP independent review (Gate H)

*X100T research and development by Bryce Joles.* **No allow-list, no suppression, no hard-coded exception, no manual known-buffer bound.**

2026-11-12. Independent reconstruction from firmware bytes. **No camera.** Data: `reports/m20-prov/may_overlap_review.json`.

## All three reconstructed from bytes, independently decoded

| PC | Bytes | Independent decode (oracle) | Capstone | Agree |
|---|---|---|---|---|
| 0x9B2560 | `01c0f1e5` | `ldrb ip,[r1,#1]!` pre-index wb, byte read, base r1 | ldrb ip,[r1,#1]! | ✓ |
| 0xBC860C | `084080e5` | `str r4,[r0,#8]` offset, word write, base r0 | str r4,[r0,#8] | ✓ |
| 0x10AA438 | `003080e5` | `str r3,[r0]` offset, word write, base r0 | str r3,[r0] | ✓ |

The independent encoding-level oracle and Capstone AGREE on all three decodes. The MAY_OVERLAP is not a decode artifact.

## Why each is MAY_OVERLAP (abstract state)

| PC | Abstract base interval | Cause |
|---|---|---|
| 0x9B2560 | [0x2, 0xB47E99] | byte-scan loop (`cmp r4,ip; bne`); base r1 is a loaded/argument pointer bounded only to a wide interval spanning the candidate; no proven object or loop-termination bound excludes it |
| 0xBC860C | [0x8, 0xBCD20C] | r0 = control-flow JOIN of a small value and a larger computed value; the join hull spans the candidate |
| 0x10AA438 | [0x10, 0x3000000] | r0 joined across branches (one path `mov r0,#0x3000000`); wide hull spans the candidate |

## Generic refinement test (Gate H rules)

For each, the question is whether a REUSABLE sound rule — not an address-specific hack — refines it to NO_OVERLAP. None does:
- 0x9B2560 would need a proven loop-termination or object bound on a loaded base; the generic analysis has no such bound, and a byte-scan can run arbitrarily far. Forbidden to assume one.
- 0xBC860C / 0x10AA438 are sound join over-approximations; clearing them needs path-sensitivity the generic join does not provide. A rule that split on the branch would have to be demonstrated on adversarial synthetic cases NOT to clear a genuine overlap — no such rule is adopted.

## Disposition

All three **PRESERVED** as MAY_OVERLAP (POSSIBLE_OVERLAP). Zero cleared. Zero became DEFINITE_OVERLAP. No address-specific logic exists in any analyzer (`grep` clean across m17/m18/m19/m20 tools).
