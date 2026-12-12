# X100T M67 — card film identity under RAW CONVERSION

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. Track D. Emulator only (experimental runner, build 4; mod from `reports/m66-prov/plan-final`, whose card
film code M67 does not change); no camera. Tool: `reports/m67_tools/card_identity.py`. Runs:
`m59-experimental/m60/qual67d/`. Check: `reports/m67-prov/checks/card-identity.json`, **6 of 6 behave as stated
below**. That is a statement of what happens, not that every behavior is acceptable (§3).

## 1. What the RAF records

The RAF M66 shot with card film 24 (`qual66f/m66-a-shot-24`) records FilmMode **0xf10a**: the card **slot** (0 → mod
film value 24, committed code 0x118). It does not record the film's name, definition or a hash. So the RAF identifies
a slot on whichever card is in the camera, not a film. No new RAF metadata was added: its storage contract (maker-note
space, stock readers, other software) is not established. No RAW file was modified; every run's RAF hashes equal to
its source.

## 2. Cases

Each case is its own boot, because the emulated card cannot be edited mid-run. It is the card a user edited on a
computer between sessions. The conversion is AS SHOT unless stated.

| Case | Card FILMS | Developed | Evidence |
|---|---|---|---|
| restored | original set (200 BAR NEG, 201 SWAPPED, 203) | BAR NEG (24) | equals M66's BAR NEG conversion; FilmMode 0xf10a; picker opens on BAR NEG (`m67-d-probe/s19.png`) |
| replaced | slot 200 holds SWAPPED's definition | **SWAPPED's rendering**, recorded as 24 (0xf10a) | equals M66's SWAPPED conversion: AS SHOT follows the slot |
| removed | no 200.JSN | **stock PROVIA** | tag unanswered (0 tags), FilmMode 0; equals the PROVIA rendering |
| invalid | 200.JSN is not a film definition | **stock PROVIA** | as removed |
| duplicate | 201 renamed BAR NEG (two films share a name) | BAR NEG (24), by slot | names do not take part in identity |
| explicit | original set; FILM SIMULATION > SWAPPED (card row 2) | SWAPPED (25) | committed 0x119, FilmMode 0xf10b; equals M66's SWAPPED conversion |

A first explicit pass (`m67-d-explicit-pass1`) counted 21 rows from the picker's top and developed ACROS+R FILTER. The
picker opens on the AS SHOT film, so the fixed run moves one row. The failed pass is kept.

Not exercised:

* **missing card:** the RAF itself lives on the card;
* **hidden:** not driven, so a hidden card film's AS SHOT behavior is not established;
* **different card:** covered by *replaced*, because a different card with a film in the same slot is the same input
  to the camera.

## 3. Assessment against the brief

* **Slot identity is not film identity.** *replaced* develops another film under the same record. The brief forbids
  claiming otherwise, and this report does not. With only the slot in the RAF, the camera cannot tell a replaced
  definition from the original. Detecting it needs a film identity recorded at capture, which needs the storage
  contract above. **Partial.**
* **PROVIA substitution is not silent everywhere, but it is silent on the main list.** For *removed* and *invalid*,
  opening FILM SIMULATION shows PROVIA/STANDARD selected (`m67-d-removed-picker/s20.png`). The RAW CONVERSION list
  itself, where a user can press Q straight away, shows no value, so a conversion can be made without seeing that
  PROVIA replaced the recorded card film. The brief asks for a refusal or a clearly disclosed behavior where feasible.
  * A refusal would have to stop stock's development from the develop hook (0x1d2dfbc), and stopping it there is not
    established safe.
  * A disclosure would need a new message on stock's RAW CONVERSION list, whose drawing path is not traced.
  * Neither was implemented in M67. **Partial, open: silent PROVIA remains possible on the main list.**
* Built-in films, duplicate names and an explicit card pick behave correctly.

NO CAMERA EXECUTION.
