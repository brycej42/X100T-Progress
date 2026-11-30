# X100T card film lifetime

*FujiMod by Jake. X100T research and development by Bryce Joles.*

2026-11-10. Fresh emulated boots, each a cold boot from the previous run's saved NAND. Card `202LIFE.JSN` (ID 202, value 26). Records `reports/custom-run/discovery10.json`.

## States

| State | Behavior | Evidence |
|---|---|---|
| Available | Loaded at boot: valid bit, picker row, tile icon | VERIFIED IN EMULATION |
| Selected | Profile film = 26; processing from the adapter's card table | VERIFIED IN EMULATION |
| Saved to a slot | The slot stores 26, the ID's value | VERIFIED IN EMULATION |
| Referenced by a recipe | Recipe names `202LIFE.JSN`; resolved at load against loaded files | VERIFIED IN EMULATION |
| Missing after a cold boot | No valid bit; a recall of the slot writes PROVIA to current settings (`fx_film_fallback`); **the slot keeps 26**; a recipe naming it is refused, so its slot recalls as stock | VERIFIED IN EMULATION |
| Reintroduced | Next boot loads it; the slot's 26 is the film again | VERIFIED IN EMULATION |
| Definition changed | The new file with the same ID is what the slot recalls; identity is the ID, as on Jake's X70 | INFERRED from the rules; not run |

The saved identifier and the effective film are distinct: after the file goes, current settings show PROVIA while the slot still holds 26. An invalid value never indexes a table: the adapter checks the valid bit before using `film_card_recipes`, and values beyond `FILM_VALUE_LIMIT` are outside every table bound.

## Required sequence

| Step | Run | Result |
|---|---|---|
| 1–2 Select the card film, save C3 | `lc-save` | Film 26, saved, clean power-off |
| 3–4 Cold boot, recall C3 | `lc-boot` | Film 26; JPEG equal to `lc-ref`: 0 differing values |
| Recipe naming the film | `lc-recipe` | Film 26; 0 against `lc-ref` |
| 5–7 File removed, cold boot, recall C3 | `lc-gone` | PROVIA; 0 against `cf-provia` |
| Recipe while the file is gone | `lc-gone-recipe` | Refused; equal to the plain slot `lc-plain1`: 0 |
| 8–10 File restored, cold boot (the reload), recall C3 | `lc-back` | Film 26 returns; 0 against `lc-ref` |
| 11 Identity and processing return | `lc-back-recipe` | Recipe loads again; 0 against `lc-ref` |

"Reload the film library" is a cold boot here: that is when this body loads card films.

## Card removed or unavailable

| Case | Behavior |
|---|---|
| Before the load | Load waits for the media check; nothing loads; UI responsive (`dd-nocard`) |
| After loading | Removing the card powered the emulated camera off (`dd-eject`); it next boots as a load without the card |
| During a recall | A recall reads RAM only (recipes and films are parsed at load); no card access |
| Read faults during the load | Not qualifiable: the emulator refuses stock's recovery access |
