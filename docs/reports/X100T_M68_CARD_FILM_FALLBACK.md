# X100T M68 — RAW CONVERSION when the AS SHOT card film is unavailable

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. Track B of M68. Static reading of the hook and of the X100T 1.11 corpus, plus the M67 card-identity runs
re-read for the controller's committed value (`m59-experimental/m60/qual67d/m67-d-*`, mod from
`reports/m66-prov/plan-final`, whose card film code M67 and M68 do not change). No new behavior was installed. No
RAF was modified. No camera.

## Where the identity is lost

A card film's shot records MakerNote FilmMode **0xf10a + slot** (M66/M67). When RAW CONVERSION opens on that RAF,
stock maps the FilmMode to the conversion's color code in its MakerNote FilmMode map; the map's **default case**
(0x1d0273c, which stores the constant −1 at offset 0xd0 of the conversion record) stores **−1** for any FilmMode it does not know. The mod's hook
there (`x100t_raw_tag_entry`, `mod/x100t_still_entry.S`) asks `x100t_raw_tag` first:

* the slot holds a loaded, valid film → the answer is `0x100 | film` (24 + slot), and AS SHOT develops that film;
* the slot is empty or its file is not a film definition → **no answer**, so stock's −1 stands.

Every later stage follows from that −1. From the M67 runs, peeking the conversion block (0xcbf34c), the developed film
word (0x1927064) and x100t_fx_raw word 21 (AS SHOT tags answered), and reading the converted JPEG's FilmMode:

| Case (M67 run) | Tags answered | Committed code (block + 8) | Developed film | Converted JPEG FilmMode | Picker opens on |
|---|---|---|---|---|---|
| restored (`m67-d-restored`) | 3 | 0x118 | 24 (the card film) | 0xf10a | the card film |
| replaced (`m67-d-replaced`) | 3 | 0x118 | 24 (**the slot's new film**) | 0xf10a | the slot's film |
| removed (`m67-d-removed`) | 0 | **0xffffffff** | 0 (PROVIA) | 0x0 (PROVIA) | PROVIA/STANDARD |
| invalid (`m67-d-invalid`) | 0 | **0xffffffff** | 0 (PROVIA) | 0x0 (PROVIA) | PROVIA/STANDARD |

So the fallback is not only a label. For an unavailable slot:

* the **conversion controller** holds no film code (−1, "unset"), which stock develops as film 0;
* the **pixels** are PROVIA's (M67: equal to the PROVIA rendering);
* the converted JPEG's **metadata** says PROVIA (FilmMode 0). It describes what was developed, so it is not mislabeled;
* the **RAF** keeps 0xf10a + slot (unchanged; the camera never writes it);
* the **picker** shows PROVIA/STANDARD selected; the RAW CONVERSION list itself shows no values for any row (stock's
  design; `qual67d/m67-d-probe/s11.png`).

This is stock's behavior for any FilmMode the camera does not know; the mod deliberately does not answer a slot it
cannot develop.

## Why no new behavior was installed in M68

The brief's preferred behavior is a visible "AS SHOT film unavailable" with an explicit replacement. Each route was
checked against what is established:

| Route | What it would need | Status |
|---|---|---|
| answer `0x100 | film` for the unavailable slot, so the controller keeps the identity | development of a card code whose slot is not loaded: `x100t_raw_develop_entry` and the film processing would be handed a film with no definition | **refused**: this is the invalid native film choice the brief forbids |
| refuse development at the develop hook (0x1d2dfbc) | a way to stop stock's development and return it to the list cleanly | not established (M67) |
| a message on stock's RAW CONVERSION list | its draw path and a stock message the list can show | not traced |
| a disabled, labeled row for the missing film in the FILM SIMULATION picker | the picker's card rows are published at card load for loaded slots only; a disabled row needs the menu routine's state 2 for setting 0x2d9's rows and a label | possible, but the user sees it only after opening the picker; not built |

None of these is established safe and visible on the main list, so the M67 behavior is kept. **Partial, open.**

## Card film historical identity

| Case | Behavior | Evidence |
|---|---|---|
| original slot, original resource | develops the recorded film | m67-d-restored |
| original slot, modified resource | develops the modified definition under the same record | m67-d-replaced (a modified file is the same input) |
| original slot, unrelated replacement | develops the replacement | m67-d-replaced |
| empty slot | PROVIA, silently on the main list | m67-d-removed |
| unreadable resource | PROVIA, silently on the main list | m67-d-invalid |
| duplicate display names | identity by slot; names take no part | m67-d-duplicate |
| different card, same slot | the same input as a replacement | covered by m67-d-replaced |
| explicitly selected available replacement | develops the chosen film, recorded as its own slot | m67-d-explicit |

A RAF names a slot, not a film, so exact historical reconstruction is not possible and is not claimed. A film
fingerprint at capture would need a MakerNote (or other) storage contract that is not established; none was added.

## Remaining dependency and next experiment

1. Exact failing condition: stock's FilmMode map default (0x1d0273c) stores −1 for an unanswered card FilmMode.
2. Reproducer: `qual67d/m67-d-removed` (and `-invalid`).
3. Observed: code −1, film 0 developed, JPEG FilmMode 0, picker PROVIA, list silent.
4. Missing evidence: a stock path that refuses a conversion and returns to the list, or a message the list draws.
5. Dependency: one of those two, traced on the X100T.
6. Next experiment: open RAW CONVERSION on a RAF stock itself cannot develop (another body's RAF on the card) and trace
   the message stock shows, if any; that message path is the candidate for a native "film unavailable" refusal.

NO CAMERA EXECUTION.
