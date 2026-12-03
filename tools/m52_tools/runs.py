# SPDX-License-Identifier: GPL-2.0-or-later
"""M52 run plan: film simulation reference set on the camera-side scene (test_chart.film_scene, entering before film
processing; the bounded chart is written after it and cannot show films). Full emulated boots of build7 through
x100t_dev.launch (approved fork plus code_buffer_commit), --native. Emulator only; no camera.

Stages:
  before  every built-in film (11 stock, 10 added) with effects off, on the M51 adapter (reports/film-processing/build)
  after   the same 21 films on the M52 adapter (relative transfer for ETERNA, Bleach Bypass, Nostalgic Neg., REALA ACE)
  compat  M52 adapter: card film 203 (base eterna) and 204, ETERNA applied by recipe, ETERNA and ACROS with every effect,
          RAW+JPEG L 3:2 and S 1:1, the nine image sizes for ETERNA, a cold restart keeping ETERNA
  transfer  emulator check of the transfer method: X100VI's Velvia and Classic Chrome as card films 205-208 (direct and
          relative to PROVIA) against X100T's stock Velvia and Classic Chrome; card films 209 (malformed, base eterna) and
          210 (unknown base) must be refused
  ui      the native film picker opened on ETERNA, stepped through the changed films (screenshots), then left unchanged
  compat-b  cold boot from m52-c-keep's card: ETERNA kept, shot without choosing a film
  keep-control, keep-control-b  m52-c-keep's path (a shot, media saved without --halt) with stock Velvia
  persist, persist-b  ETERNA and stock Velvia saved with no shot (--halt), then cold boots shooting without choosing
Usage: python reports/m52_tools/runs.py STAGE [--workers N]"""
import argparse
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
import json  # noqa: E402
from m47_tools.runs import QUALITY, keys, run  # noqa: E402
from m49_tools.runs import recipes  # noqa: E402
from m50_tools.runs import favorite, films_card  # noqa: E402
from x100t_dev.custom_run import BACK, OUT, effects, select, text  # noqa: E402

SCALE = 0.67
OFF = (0,) * 8
# (slug, native film value): stock picker order, then the adapter's added films. Neutral (19) is editor-only
# (film_assets.EDITOR_ONLY): a card film base, not a picker entry.
STOCK = (('provia', 0), ('velvia', 3), ('astia', 1), ('classic-chrome', 13), ('pro-neg-hi', 12), ('pro-neg-std', 11),
         ('monochrome', 7), ('mono-ye', 9), ('mono-r', 8), ('mono-g', 10), ('sepia', 5))
ADDED = (('eterna', 14), ('classic-neg', 15), ('bleach-bypass', 16), ('nostalgic-neg', 17), ('reala-ace', 18),
         ('acros', 20), ('acros-ye', 21), ('acros-r', 22), ('acros-g', 23))
FILMS = STOCK + ADDED
SCENE = ('--media', OUT / 'build7', '--film-scene', SCALE)


CARDS = DEV / 'reports/m52-prov/cards'
EVERY = (2, 1, 4, 2, 2, 2, 2, 7)       # grain STRONG LARGE, halation ULTRA NEUTRAL LARGE, chrome and FX Blue STRONG, clarity -2
LIBRARY = DEV / 'reports/m49-prov/cards/library.json'


def card_film(name, recipe):
    """A card film file carrying every group of a recipe on base provia (gain source PROVIA, as the added films)."""
    return json.dumps(dict(name=name, base='provia', matrix=recipe['matrix'], chroma=recipe['chroma'],
                           luma=dict(bounds=recipe['bounds'], shift=recipe['corrections'], gain=recipe['gains']),
                           tone_curve=dict(combined=dict(widths=recipe['segments'], points=recipe['points']))), indent=1) + chr(10)


def transfer_card():
    """205 X100VI Velvia direct, 206 relative; 207 X100VI Classic Chrome direct, 208 relative; 209 and 210 refused."""
    CARDS.mkdir(parents=True, exist_ok=True)
    path = CARDS / 'transfer.json'
    if path.exists():
        return path
    import x100t_dev  # noqa: F401
    from x100t_dev import film_transfer, x100vi_films
    engine, extracted, provia_t = film_transfer._context()
    generator = x100vi_films.generator()
    spec = {}
    for number, value, label in ((205, 3, 'VI Velvia'), (207, 13, 'VI Classic Chrome')):
        source = engine['films'][value]
        band = source['luma_bands'][0]
        common = dict(bounds=band['boundaries']['raw'], corrections=band['values']['corrections'],
                      gains=band['values']['gains_x256'] if band['enabled'] else [254] * 5)
        ids = source['tone'][0]['curve_ids_by_remap_slot'][0]
        tone = generator.fit([engine['curves'][i] for i in ids])
        direct = dict(common, matrix=source['colour_matrix']['coefficients']['q10'],
                      chroma=source['chroma_matrix']['coefficients']['q10_builder_order'], segments=tone['segments'], points=tone['points'])
        moved = film_transfer.transfer(value, engine, extracted, provia_t)
        relative = dict(common, matrix=moved['matrix'], chroma=moved['chroma'], segments=moved['segments'], points=moved['points'])
        spec[f'FUJIMOD/FILMS/{number}.JSN'] = card_film(label + ' direct', direct)
        spec[f'FUJIMOD/FILMS/{number + 1}.JSN'] = card_film(label + ' relative', relative)
    spec['FUJIMOD/FILMS/209.JSN'] = json.dumps(dict(name='Malformed', base='eterna', matrix=[1, 2])) + chr(10)
    spec['FUJIMOD/FILMS/210.JSN'] = json.dumps(dict(name='Unknown base', base='superia')) + chr(10)
    spec['FUJIMOD/SETTINGS.JSN'] = '{}' + chr(10)
    path.write_text(json.dumps(spec, indent=1, sort_keys=True) + chr(10))
    return path


def jobs(stage):
    if stage in ('before', 'after'):
        prefix = 'm52-b-' if stage == 'before' else 'm52-a-'
        return [(prefix + slug, (*SCENE, '--drive', keys(OFF, film=value))) for slug, value in FILMS]
    if stage == 'transfer':
        card = ('--media', OUT / 'build7', '--film-scene', SCALE, '--recipe-card', transfer_card())
        return [(f'm52-t-{number}', (*card, '--drive', keys(OFF, film=24 + number - 200))) for number in (205, 206, 207, 208)]
    if stage == 'compat':
        films = ('--media', OUT / 'build7', '--film-scene', SCALE, '--recipe-card', films_card())
        library = ('--media', OUT / 'build7', '--film-scene', SCALE, '--recipe-card', LIBRARY)
        out = [('m52-c-card203', (*films, '--drive', keys(OFF, film=27))),
               ('m52-c-card204', (*films, '--drive', keys(OFF, film=28))),
               ('m52-c-recipe-every', (*library, '--drive', text(recipes(8)))),
               ('m52-c-manual-every', (*SCENE, '--drive', keys(EVERY, film=14))),
               ('m52-c-fav-every', (*library, '--drive', text(recipes(8) + favorite(1) + effects(OFF) + ['FILM0'] + select(1)))),
               ('m52-c-acros-every', (*SCENE, '--drive', keys(EVERY, film=20))),
               ('m52-c-raw-l32', (*SCENE, '--drive', text(QUALITY + keys(OFF, k=0, film=14).split()))),
               ('m52-c-raw-s11', (*SCENE, '--drive', text(QUALITY + keys(OFF, k=8, film=14).split()))),
               ('m52-c-keep', (*SCENE, '--save-media', '--drive', keys(OFF, film=14)))]
        out += [(f'm52-c-size{k}', (*SCENE, '--drive', keys(OFF, k=k, film=14))) for k in range(1, 9)]
        return out
    if stage == 'ui':
        look = ['OPEN', 'FILMROW', 'SHOW', 'EXE_M', 'SHOW'] + ['DOWN', 'SHOW'] * 5 + [BACK, 'SHOW', 'EXIT']
        return [('m52-u-picker', (*SCENE, '--shots', 0, '--drive', text(keys(OFF, film=14).split() + look)))]
    if stage == 'compat-b':
        return [('m52-c-keep-b', ('--media', OUT / 'm52-c-keep', '--film-scene', SCALE, '--drive', 'WAIT2'))]
    if stage == 'keep-control':
        return [('m52-c-keepv', (*SCENE, '--save-media', '--drive', keys(OFF, film=3)))]
    if stage == 'keep-control-b':
        return [('m52-c-keepv-b', ('--media', OUT / 'm52-c-keepv', '--film-scene', SCALE, '--drive', 'WAIT2'))]
    if stage == 'persist':
        # Saved the way M43/M47/M48 saved media (no shot, halted), ETERNA and stock Velvia as a control.
        return [(f'm52-p-{slug}', (*SCENE, '--shots', 0, '--save-media', '--halt', '--drive', keys(OFF, film=value)))
                for slug, value in (('eterna', 14), ('velvia', 3))]
    if stage == 'persist-b':
        return [(f'm52-p-{slug}-b', ('--media', OUT / f'm52-p-{slug}', '--film-scene', SCALE, '--drive', 'WAIT2'))
                for slug in ('eterna', 'velvia')]
    raise SystemExit('unknown stage ' + stage)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage')
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    with ThreadPoolExecutor(args.workers) as pool:
        for name, code in pool.map(run, jobs(args.stage)):
            print(name, code, flush=True)


if __name__ == '__main__':
    main()
