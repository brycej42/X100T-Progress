# X100T M86 — Film names in playback

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-22. Stock playback shows a film badge only for its own films. For an added film it showed nothing useful. M86 shows the added film's
own badge, taken from the photo's MakerNote and not from the camera's current setting.

## 1. What changed

`mod/x100t_playback_film.c`, 236 bytes, on in the proposed default (`X100T_PLAYBACK_ICONS=0` leaves it out). It hooks the first film
question in each of stock's four playback screens, and the matching draw call. Everything stock already draws is left alone. The idea is
upstream's (a private upstream change); the addresses and code are the X100T's own.

## 2. Evidence

One card with a photo for every film (`reports/m86_tools/icon_runs.py`, `reports/m86-prov/icons/compare.json`). Stock, mod with
icons and mod without them were compared photo by photo.

| Photo | Standard screen | Information screen |
|---|---|---|
| 11 stock films | same as stock | same as stock |
| 9 added films (ETERNA to ACROS+G) | **own badge added**, 34 × 30 pixels | **own badge added**, 27 × 23 pixels |
| Card film, file present | **badge added** | **badge added** |
| Card film, file missing | same as stock | same as stock |
| Unknown film number, or a later Fujifilm film | same as stock | same as stock |

For the added films only the badge's own box changes. One photo (MONOCHROME+G) differs from stock by a single pixel elsewhere on the
information screen, outside the film area; its cause was not traced. Nine of the photos are one ETERNA picture with only its film tag replaced, so that the
screens differ in nothing else; the tag values are those the mod writes.

* **Stock films look exactly like stock**, including PROVIA, for which stock draws no badge on the standard screen.
* **The film comes from the photo:** all photos were viewed with one camera setting, and each shows its own film.
* The card also covers an unknown film number and a card film whose file is missing: both keep stock's appearance.

## 3. Not covered

* RAW+JPEG pairs, and photos made by another camera model: UNEXERCISED.
* Every run starts the camera cold with the card in place, so cold start is covered.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
