# X100T M87 — Baseline and write guard

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-23. All work offline and emulator-only. Nothing was committed, pushed, posted or downloaded.

## 1. M86, checked before any change

| Item | Recorded by M86 | Read now |
|---|---|---|
| Seal m86-end | 4,699 entries, manifest `4c191a07c2dc3e521a22585f9b866e4ca7a878c49a7b116603a26af6ad39640f` | the same; every entry verifies |
| Final regression | 3,983 passed, 0 failed, 0 skipped | the same, from its log |
| Emulator faults and input mutations | 79 handled, 0 mutations | the same |
| Loader and supervisor | 22 passed | the same |
| Proposed default image | 307,576 bytes, 20,104 free | rebuilt from source, **byte-identical** (`3213823d…`) |

**18 seals, m69 to m86: 0 bad, 0 missing** (`reports/m87-prov/baseline/seals.json`). Firmware 1.11, the approved emulator (`bd5b709e…`) and
experimental builds 4 to 12 match their registered hashes (`identity.json`). **No discrepancy was found.**

## 2. Write guard

Guard 87 was on before the first experiment. Every M87 tool, test and queue runs under it. It refuses writes to the evidence and seals of
every earlier milestone, and content and modification time are both checked at the end. Runs are named `m87-*`; failed and withdrawn runs
are kept.

## 3. Evidence classes

| Kind of evidence | What it can support |
|---|---|
| Host test | The code's logic on this computer. **HOST-ONLY** |
| Approved emulator | Stock's menus, photos and files in emulation. **VERIFIED (emulator)** |
| Experimental build 12 | The same, for parts the approved one lacks: finder, phone, RAW CONVERSION. Always named |
| Development option | Built and tested, off by default. **DEVELOPMENT-ONLY** |
| Controlled photo comparison | What an effect does to pixels in this emulator, not on a real sensor |

Approved classes are unchanged from M86, and the check that refuses any other runs before publishing and again before sealing.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
