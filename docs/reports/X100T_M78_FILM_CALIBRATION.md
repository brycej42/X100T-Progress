# X100T M78 — film calibration comparison (§31, a private upstream change)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-11. Compare only (§31): nothing integrated, no film row changed.

## 1. Source

* **PR:** itsties' draft a private upstream change, commit `e0374fc1560b`, "Film golden: proposed X100T rows for the four added films (a private upstream change)".
* **Diff:** one file, `film-sims/tests/golden/remapped-films.json` (private source), +18 lines.
* **Retrieval:** read-only partial-clone fetch; diff saved at `upstream-m78-src/pr2678-e0374fc1.diff`.
* **Method, per the commit message:** "lib/films already transfers these X100VI films per body ... the relative-to-PROVIA method X100T-Progress M52 shows is needed". It adds "these rows have no camera comparison yet".

## 2. Comparison

Tool: `reports/m78_tools/calibration_compare.py`, output `reports/m78-prov/calibration/compare.json`. Our rows are the ones the mod compiles (`film_processing_mod.recipes_source()`, M52 transfer). The film matching is one-to-one and confirmed by our profile names.

| Film | Our enum | Matrix max abs diff (q10) | Chroma max abs diff | Segments | Points max abs diff (of 16383) | Identical |
|---|---|---|---|---|---|---|
| ETERNA | 18 | 68 | 116 | equal | 991 | no |
| BLEACH BYPASS | 20 | 67 | 74 | equal | 752 | no |
| NOSTALGIC NEG. | 21 | 130 | 157 | equal | 648 | no |
| REALA ACE | 22 | 71 | 147 | equal | 460 | no |

## 3. Reading

* **Same family:** both sets are relative-to-PROVIA transfers. Segment layouts agree exactly.
* **The numbers differ.** Upstream maps colors through lib/films' cross-camera mapping and the tone through its per-body PROVIA calibration. Ours multiplies by inverse X100VI PROVIA and X100T PROVIA directly (M52, `film_transfer.py`).
  * Tone differences are largest in the shadows; ETERNA's first points differ most.
  * Matrix coefficients differ by at most 130/1024, about 0.13.
* **No winner.** Neither set has a camera reference, and the emulator's sensor colors are not colorimetric (B-06). Which is closer to a real X100T is unknown, so neither replaces the other.
* **Calibration path:** a camera capture of the same scene with PROVIA and each film. That is physical work, NO-GO in M78.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
