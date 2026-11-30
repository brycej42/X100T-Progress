# X100T milestone 30: FujiMod features: HIDE FILMS page and recipe EXIF (Gate 6)

*X100T research and development by Bryce Joles. Feature definitions from FujiMod by Jake Teton-Landis (hide-films README on the private upstream repository main; read only, no code reused).*

2026-11-19. **Host-only and emulator-only. No firmware change and no camera.**

## HIDE FILMS page (`src/x100t_dev/hide_films_page.py`)

The page model a user would see, operating on the card's files:

- **Rows.** It lists the 20 built-in film values the X100T mod can show (IDs 0–23, names from the recipe editor) and every card film actually present (`FUJIMOD/FILMS/NNN*.JSN`, IDs 200–215), each with SHOW or HIDE.
- **Saving.** `save()` writes `{"films": {"hidden": [...]}}` into SETTINGS.JSN atomically, keeping every other section.
- **Rules kept from FujiMod.** The last shown film cannot be hidden. IDs not on the page are dropped on save.

**Editor fix found by this work.** `recipe_editor.CardLayout.save` used to rewrite SETTINGS.JSN as only `{"recipes": …}`, which **erased a saved hidden set**. It now keeps other sections. The recorded editor outputs are unchanged, and the 121 editor, recall and analysis tests pass.

**Emulator, end to end** (`m30-page-*`):

- **Hidden boot.** The page hid Pro Neg. Hi (12) and card 202, and the editor then saved a C7 recipe. All four pickers lack 12 and 26, in exact order.
- **Recall.** C5 (Pro Neg. Hi) still applies film 12. The readback and JPEG patch means equal the recorded `base1-c5`.
- **Unhide.** The page unhid both; the next boot shows every row.

The on-camera page itself (a lib/menu port) is not built. This page edits the same setting the emulated mod reads.

## Recipe EXIF (`src/x100t_dev/recipe_exif.py`)

A host-side SD transform: a recipe shot's JPEG gains IFD0 `ImageDescription` with a compact recipe summary.

- **Example:** `FM:I1 CC DR400 AWB+0+0 H+0S+0C+0Sh+0N+0 ISO800`.
- **A stock shot (no recipe) is returned byte-identical.**

**Why it is in place.** The X100T Exif APP1 is 65,468 bytes, 67 under the segment limit, because of its thumbnail. The tag is therefore inserted into IFD0 in place, and every absolute TIFF offset after the insertion point is re-based:

- IFD0 values;
- the Exif, GPS and Interop pointers;
- the IFD1 pointer and thumbnail offset.

The Fuji MakerNote uses offsets relative to itself and is unaffected. Only the recipe name is shortened to fit the remaining room (54 characters on these files). If the fixed fields do not fit, it refuses.

**Tests** (`test_m30_gates.py`, `test_m30_features.py`):

- the description is exact;
- every content tag in IFD0, Exif and Interop is unchanged, and pointers moved by exactly 12;
- all bytes after APP1 are identical;
- decoded pixels are identical;
- an editor-written recipe (I1) on its real recall shot;
- the stock control shot has no description and is unchanged.

**Refusals:**

- not a JPEG;
- no Exif;
- an existing description;
- an invalid recipe or wrong type;
- the fixed fields not fitting;
- in-place rewrite;
- overwrite.

## Tracker (`reports/m30-prov/fujimod_tracker_m30.json`)

**0 status changes.** Counts stay **4 EMULATOR_ONLY / 52 NOT_IMPLEMENTED**.

| Feature | Status | Shown by tests | Still needs |
|---|---|---|---|
| `hide-films` | EMULATOR_ONLY (since M29) | `films.hidden` hides built-in and card films in all pickers; selected film kept; recipes and JPEG unchanged; page model edits and persists the set | on-camera HIDE FILMS page (lib/menu port), FujiMod default set, any physical run |
| `recipe-exif` | NOT_IMPLEMENTED | host SD transform on emulator JPEGs | in-camera EXIF writer (locate stock's EXIF path), any physical run |
