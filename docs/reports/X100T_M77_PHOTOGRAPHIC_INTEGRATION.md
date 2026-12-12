# X100T M77: photographic integration review

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

M77 reviewed the upstream photographic items (§25-§33). It copied no source and changed no image path, so every image-path pin stays as M76 sealed it. The five-level validation (§39) follows the classification below.

| Item | Upstream | Class | M77 result | Next action |
|---|---|---|---|---|
| Card-film BKT (§25) | — | — | unchanged from M76 (X100T_M76_CARD_FILM_BRACKETING.md); stock FILM SIMULATION BKT identical on builds 4 and 5 (`m77-s-fbkt-*`) | none |
| Fractional RAW CONVERSION (§26) | — | — | unchanged from M72/M73 | none |
| Film accuracy (§27) | a private upstream change | ADAPTABLE | not compared in M77 | compare the ETERNA, BLEACH BYPASS, NOSTALGIC NEG. and REALA ACE rows with M70's held-out records |
| SMOOTH SKIN (§28) | a private upstream change | INCOMPATIBLE | other body and processor | separate EXR II research |
| VIGNETTE (§29) | a private upstream change | ADAPTABLE | unmerged, permission unrecorded: not copied | independent X100T implementation (M78 candidate) |
| GRAIN (§30) | a private upstream change | ALREADY EQUIVALENT | our limits (4896 x 3264, pitch 9888) equal the upstream X100T target fields | none |
| NR (§31) | a private upstream change (NR part) | SUPERSEDED for aspects | NR words as M73 measured; NOISE REDUCTION modes stay BLOCKED (B-05 family) | compare a private upstream change's NR words with M73's |
| Multiple exposure (§32) | a private upstream change | RESEARCH ONLY | closed without merge | none |
| Disposable (§33) | a private upstream change | ADAPTABLE / INCOMPATIBLE | no DISPOSABLE mode in our mod | M78 candidate |

## Five-level validation (§39)

| Level | Meaning | M77 status |
|---|---|---|
| 1 | host model | unchanged (M70-M76 host tests pass in the final regression) |
| 2 | approved emulator, mod installed | NAME RECIPE runs (plan-name2); M76 image runs carried |
| 3 | experimental build 5 parity | 13 stock pairs identical with build 4; naming runs repeated on build 5 |
| 4 | held-out or reference comparison | none new in M77 |
| 5 | camera | NOT EXERCISED |

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
