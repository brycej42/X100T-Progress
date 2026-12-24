# X100T M83 — Baseline verification

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-17. Classification: **VERIFIED**. M83 started from the sealed M82 state. Tool: `reports/m83_tools/baseline.py`
(stages `seals`, `identity`). Outputs: `reports/m83-prov/baseline/seals.json` and `identity.json`.

## 1. Seals m69–m82

Every entry of every seal was rehashed against its manifest: 0 bad, 0 missing in all fourteen.

| Seal | Entries | Manifest SHA-256 |
|---|---|---|
| m69-end | 2,980 | e5ac26ce527e9654… |
| m70-end | 5,125 | c0ff7f0861d6c27d… |
| m71-end | 2,670 | 4cdfc47ca68a9959… |
| m72-end | 9,837 | 5ff580bc45703701… |
| m73-end | 12,751 | b58eaff296f6ff4d… |
| m74-end | 8,721 | 3b6ea24ffac8391a… |
| m75-end | 7,885 | 639819fb27566cd5… |
| m76-end | 9,427 | e19aab6f63da4dcb… |
| m77-end | 2,616 | 16d9187113889821… |
| m78-end | 2,631 | 2bba5a30859e7249… |
| m79-end | 2,795 | 4279cad8bc4b9a87… |
| m80-end | 2,940 | 48a7f4893306616a… |
| m81-end | 3,220 | 5edbb97202cb6c8d… |
| m82-end | 3,381 | 964e3f3a661315ab… |

Live drift against m82-end at the start of M83: one file, `shims/sitecustomize.py`. That is the M83 write-guard hook,
added deliberately (X100T_M83_ARCHIVE_PROTECTION.md); its M82 copy is kept in `m59-experimental/m83/pre-m83`.

## 2. Identity

| Item | Bytes | SHA-256 | Registered |
|---|---|---|---|
| Firmware X100T 1.11 `FPUPDATE.DAT` | 53,086,984 | 8c84b29e3b9b4b73… | match |
| Emulator `fujimod/_native.pyd` | 130,189,824 | bd5b709ef091c25e… | match |
| Experimental builds 4–10 | per `identity.json` | — | every package digest matches its registration |

## 3. M82 configuration as found

* **ARM default:** image 320,412 B, headroom 7,268 B. **Thumb opt-in:** 306,268 B, headroom 21,412 B. Allocation
  327,680 B (0x5A0000–0x5F0000).
* Playback hooks opt-in (`X100T_PLAYBACK=1`), RAF geometry opt-in (`X100T_RAF_GEOMETRY`), Thumb opt-in
  (`X100T_THUMB`).
* B-25 resolved (M82); B-26 open at the start of M83.
* M82 final regression: 3,626 passed, 0 failed, 0 skipped; loader and supervisor 22 passed; 79 handled faults.

All of these match the M82 handoff.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
