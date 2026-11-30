# X100T milestone 21: candidate adversarial review (Gate 5)

*X100T research and development by Bryce Joles.* **No address-specific suppression, no allow-list, no "known false positive" path.**

2026-11-12. The three MAY_OVERLAP under the end-to-end census. **No camera.** Data: `reports/m21-prov/effect_census.json` (flagged), `reports/m20-prov/may_overlap_review.json`.

## Preserved under the independent end-to-end census

| PC | Form | Still MAY_OVERLAP? |
|---|---|---|
| 0x9B2560 | ldrb pre-index (byte-scan loop) | Yes |
| 0xBC860C | str offset (join hull) | Yes |
| 0x10AA438 | str offset (join hull) | Yes |

The oracle-driven end-to-end census (which analyzes a superset of M20's population) reports exactly these three and no new ones. 0 became DEFINITE_OVERLAP.

## Source audit

`grep` across `reports/m21_tools/*.py`, `reports/m20_tools/*.py`, `reports/m19_tools/*.py`, `reports/m17_tools/interval_domain.py`: the three addresses appear in NO analyzer/checker logic — no constant, allow-list, "known false positive" path, or address-specific override. They are ordinary outputs of the general analysis.

## Clearance rule

A MAY result may become NO_OVERLAP only via a generic proof rule that also passes equivalent synthetic fixtures. No such rule applies: each base is a wide loaded/joined interval with no proven object/loop bound. Preserved.
