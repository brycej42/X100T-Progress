# Credits

**X100T research, development and this repository:** Bryce Joles. This includes the original halation SIZE, ULTRA and
RED extensions, CLARITY, the LIGHT LEAKS, FILM BORDERS, NEGATIVE and DATE STAMP implementations, half-step tone,
the added aspect ratios, the native text entry, the native recipe list, save, update, duplicate, delete, naming and
favorites, the RAW CONVERSION integration, settings format 3 and its migration, the relative film transfer, the native menu
architecture, the memory-layout checks, the emulator patches and the Unicorn code-buffer correction.

**Thanks** to the people whose work this project builds on or learned from:
- Jake Teton-Landis
- itsties (Ties)
- andywot (HTCake)
- Christopher Rudmin (Christopherru)
- Taylor Chapman
- MariMul
- frogboy33b
- tho160
- tomasrotger
- Daniel Cook

## Attribution of external work

| Work | Author | How it is used | In this repository |
|---|---|---|---|
| FujiMod and its emulator | Jake Teton-Landis and contributors | the emulator every run uses; the feature set, option names, recipe keys and the documented behavior of LIGHT LEAKS, FILM BORDERS and DATE STAMP that this project follows (fujimod.com manual and mod READMEs, read only) | not included; our changes to it are in `emulator-patches/` |
| Unicorn (vendored by FujiMod) | the Unicorn Engine authors | the CPU emulator inside FujiMod; unchanged | not included |
| Tone-effects library (MONOCHROMATIC COLOR's source, VIGNETTE) | Taylor Chapman, with contributions by Jake Teton-Landis and MariMul; VIGNETTE port by tomasrotger | MONOCHROMATIC COLOR's toning stage is adapted from it; VIGNETTE is built unchanged for development, with permission for local use | not included |
| Grain, Color Chrome / FX Blue, halation engines; effect icon motifs | Taylor Chapman | built unmodified into our emulated mod, with permission for local use. Our RED color is a patch to his halation engine | not included |
| X70 reverse-engineering facts, catalog layout, record-memory lease, film generator rules | Jake Teton-Landis | read at run time; several of our modules follow its rules or names, as their headers say | not included; four of our files that follow it are held back (docs/HELD_BACK.md) |
| Menu ABI claims, X100T port work (including the additional memory-range claim examined in M51), SD-host facts, X100VI film backports, the shared-film principle for ported films, hue stage model | andywot, itsties, Christopher Rudmin and others, as each report credits | checked independently; facts reconciled in the milestone reports | not included |
| SMOOTH SKIN engine; playback and RAF geometry of shaped captures; playback film icons | Christopher Rudmin | SMOOTH SKIN built unchanged with permission for local use; the playback and RAF hooks adapted (held back); the film-icon approach followed in our own code | not included |
| CUSTOM SETTINGS BKT and framing findings, with their X100T ports | Jake Teton-Landis, itsties | the approach and stock facts followed in our own code | not included |
| Newer FujiMod emulator work (access point, PC and phone paths, status-frame input) | Jake Teton-Landis, Christopher Rudmin, itsties, frogboy33b | integrated into our opt-in experimental builds | not included |
| X100T stock walkthroughs | tho160 | facts compared with ours | not included |
| libfuji PTP/IP packet layout (MIT) | Daniel Cook | the packet a virtual phone sends, as data | described in `tools/m78_tools/phone_probe.py` |
| Reviews, facts and discussion in the FujiMod community | the people above and others | background; specific reconciliations are in the milestone reports | — |

Fujifilm, X100T, X100VI and film simulation names are Fujifilm's. Screenshots show the emulated stock interface for
documentation only.
