# SPDX-License-Identifier: GPL-2.0-or-later
"""M64 MONOCHROMATIC COLOR captures (reports/m64_tools/runs.py stage mono, then mono-b). Full emulated boots of build7,
--native; every setting by native keys after the stock keys (a menu change first leaves the menu on SHOOTING 6, where
the film-row search fails: M58 attempts/on-off-order). Emulator only; no camera.

Each toned run has an untoned twin with the same film, size and effects, so the measurement (mono_check.py) compares
luma, chroma and the frame between them."""
import json
from pathlib import Path

from m47_tools.runs import QUALITY, keys
from m49_tools.runs import recipes
from m50_tools.runs import save as save_current
from m56_tools.runs import reset
from x100t_dev.custom_run import OUT, borders, mono_color, negative, save, select, stamp, text

DEV = Path(__file__).resolve().parents[2]
RUNS = DEV / 'reports/custom-run'
# x100t_fx_mono (pairs, film, steps, passes) and the built table, from llvm-nm of the build7 image (sha 0ae475ae...,
# 294,796 bytes): x100t_fx_mono 0x5db794, mono_table 0x5e7d88 (cb[256], cr[256]).
PEEK = ('--peek', DEV / 'reports/m64_tools/peek-mono.json')
CHART = ('--media', OUT / 'build7', '--chart', *PEEK)
SCENE = ('--media', OUT / 'build7', '--film-scene', 0.67, *PEEK)
EVERY = (2, 1, 4, 2, 2, 2, 2, 7, 2, 2, 1)       # M56's every-effect values (grain to leaks)
CARDS = DEV / 'reports/m64-prov/cards'
TONE = (5, -3)
EXTREMES = {'wc9': (9, 0), 'wcm9': (-9, 0), 'mg9': (0, 9), 'mgm9': (0, -9), 'both9': (9, 9)}


def shot(base, film=20, tone=None, k=0, values=None, frame=None, neg=False, stamped=False, before=(), after=()):
    drive = keys(values, k=k, film=film, before=before).split() if values else keys(k=k, film=film, before=before).split()
    if frame is not None:
        drive += borders(1, frame)
    if neg:
        drive += negative(1)
    if stamped:
        drive += stamp(1)
    if tone is not None:
        drive += mono_color(*tone)
    return (*base, '--drive', text(drive + list(after)))


def recipe_card():
    CARDS.mkdir(parents=True, exist_ok=True)
    path = CARDS / 'mono.json'
    good = dict(v=1, name='Toned Acros', film_simulation='Acros', monochromatic_color='WC +5 MG -3')
    bad = dict(v=1, name='Bad Toning', film_simulation='Acros', monochromatic_color='WC +12')
    spec = {'FUJIMOD/RECIPES/A_TONE.JSN': json.dumps(good, indent=1) + chr(10),
            'FUJIMOD/RECIPES/B_BAD.JSN': json.dumps(bad, indent=1) + chr(10), 'FUJIMOD/SETTINGS.JSN': '{}' + chr(10)}
    path.write_text(json.dumps(spec, indent=1, sort_keys=True) + chr(10))
    return path


def jobs():
    out = [('m64-m-acros-off', shot(CHART)),
           ('m64-m-acros-tone', shot(CHART, tone=TONE)),
           # set, then back to 0: the untoned output again, byte for byte
           ('m64-m-acros-zero', shot(CHART, tone=TONE, after=mono_color(0, 0))),
           ('m64-m-scene-acros-off', shot(SCENE)),
           ('m64-m-scene-acros-tone', shot(SCENE, tone=TONE))]
    out += [(f'm64-m-scene-acros-{label}', shot(SCENE, tone=tone)) for label, tone in EXTREMES.items()]
    # ACROS Ye, R, G; MONOCHROME and its Ye, R, G filters: each untoned and toned
    for film in (21, 22, 23, 7, 8, 9, 10):
        out += [(f'm64-m-scene-f{film}-off', shot(SCENE, film=film)), (f'm64-m-scene-f{film}-tone', shot(SCENE, film=film, tone=TONE))]
    # SEPIA and PROVIA: the setting must leave them unchanged
    for film in (5, 0):
        out += [(f'm64-m-scene-f{film}-off', shot(SCENE, film=film)), (f'm64-m-scene-f{film}-tone', shot(SCENE, film=film, tone=TONE))]
    # nine sizes (size 0 is m64-m-acros-*), each untoned and toned
    for k in range(1, 9):
        out += [(f'm64-m-size{k}-off', shot(CHART, k=k)), (f'm64-m-size{k}-tone', shot(CHART, k=k, tone=TONE))]
    # RAW+JPEG at L 3:2 and S 1:1 (the RAF must not change)
    out += [('m64-m-raw-l32-off', shot(CHART, before=QUALITY)), ('m64-m-raw-l32-tone', shot(CHART, before=QUALITY, tone=TONE)),
            ('m64-m-raw-s11-off', shot(CHART, k=8, before=QUALITY)), ('m64-m-raw-s11-tone', shot(CHART, k=8, before=QUALITY, tone=TONE))]
    # every effect, the frame, NEGATIVE and the stamp: toning before the frame, NEGATIVE after
    out += [('m64-m-every-off', shot(SCENE, values=EVERY, frame=4, stamped=True)),
            ('m64-m-every-tone', shot(SCENE, values=EVERY, frame=4, stamped=True, tone=TONE)),
            ('m64-m-every-neg-off', shot(SCENE, values=EVERY, frame=4, neg=True, stamped=True)),
            ('m64-m-every-neg-tone', shot(SCENE, values=EVERY, frame=4, neg=True, stamped=True, tone=TONE)),
            ('m64-m-border4-off', shot(CHART, frame=4)), ('m64-m-border4-tone', shot(CHART, frame=4, tone=TONE))]
    # persistence: a recipe (and a refused one), C1, RESET, SAVE CURRENT SETTINGS, a kept card for the cold boot
    out += [('m64-m-recipe', ('--media', OUT / 'build7', '--chart', '--recipe-card', recipe_card(), *PEEK, '--drive',
                              text(keys(film=20).split() + recipes(0)))),
            ('m64-m-c1', shot(CHART, tone=TONE, after=save(1) + mono_color(0, 0) + select(1))),
            ('m64-m-reset', shot(CHART, tone=TONE, after=reset('ok'))),
            ('m64-m-save-current', shot(CHART, tone=TONE, after=save_current(36)) + ('--save-media',)),
            ('m64-m-keep', shot(CHART, tone=TONE) + ('--save-media',))]
    return out


def jobs_b():
    """The kept card booted cold: the setting, from FXSETS.BIN, tones the next ACROS shot."""
    return [('m64-m-keep-b', ('--media', RUNS / 'm64-m-keep', '--chart', *PEEK, '--drive', 'WAIT2'))]
