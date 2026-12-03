# SPDX-License-Identifier: GPL-2.0-or-later
"""M52: the authoritative film simulation inventory of the X100T emulator build (X100T_M52_FILM_SIMULATION_ACCURACY.md).

Every film a picker or card can select: X100T's 11 stock films, the adapter's added films (values 14-23; Neutral is
editor-only, a card film base), and card films (values 24-39, FUJIMOD/FILMS 200-215). Each row: display name, value
and slug, origin, base, conversion tables (gain source, curve), color and tone stages, monochrome behavior,
calibration source, provenance, limitations and accuracy classes. Measurements come from the M52 camera-side scene
runs (reports/m52_tools/measure.py). Writes reports/m52-prov/film-inventory.json. Never edit the output by hand.
Usage: python reports/m52_tools/film_inventory.py"""
import json
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
import x100t_dev  # noqa: E402,F401
from x100t_dev import film_assets, film_processing_mod, film_sources  # noqa: E402
from m52_tools.measure import measure  # noqa: E402

OUT = DEV / 'reports/m52-prov/film-inventory.json'
NO_HARDWARE = 'physical camera verification unavailable'
STOCK_NAMES = {0: 'PROVIA/STANDARD', 3: 'Velvia/VIVID', 1: 'ASTIA/SOFT', 13: 'CLASSIC CHROME', 12: 'PRO Neg. Hi', 11: 'PRO Neg. Std',
               7: 'MONOCHROME', 9: 'MONOCHROME + Ye FILTER', 8: 'MONOCHROME + R FILTER', 10: 'MONOCHROME + G FILTER', 5: 'SEPIA'}
STOCK = dict(origin='stock', calibration='X100T 1.11 firmware tables and stock configuration defaults (film_sources.py)',
             provenance='Fujifilm stock processing, executed unmodified under emulation; words equal the shadow (rec-sweep-1)')
X100VI = "X100VI 1.31 factory film inputs (x100vi/film-engine.json, Jake's extractor), fitted with Jake's fit()"
ADDED = {
    'eterna': dict(source=18, provenance=X100VI + '; M52: carried relative to PROVIA (film_transfer.py)',
                   limitations='no active extra color group lost; tone fitted to 9 segments'),
    'classic-neg': dict(source=19, provenance="Jake's X70 camera calibration (calibrated_films.json), X70 values as numbers",
                        limitations='X100VI uses three channel curves (19/20/21) merged into one; X100T has no per-channel curve '
                                    'register; calibrated on X70 (same sensor generation), not on X100T'),
    'bleach-bypass': dict(source=20, provenance=X100VI + '; M52: carried relative to PROVIA',
                          limitations='active extra-color selector 7 lost'),
    'nostalgic-neg': dict(source=21, provenance=X100VI + '; M52: carried relative to PROVIA',
                          limitations='active extra-color selector 8 lost; channel curves 27/28/29 merged into one'),
    'reala-ace': dict(source=22, provenance=X100VI + '; M52: carried relative to PROVIA',
                      limitations='six-row selective-color group lost'),
    'neutral': dict(source=None, provenance="identity matrix, chroma and tone (Jake's generator); unity gain (gain source 255)",
                    limitations='editor-only: a card film base, not in the native picker'),
}
ACROS = dict(provenance='tone: X100VI ACROS curve 8 against X100VI PROVIA, carried onto X100T PROVIA (acros_recipes.tone); '
                        'matrix: X100T stock monochrome or filter matrix; zero chroma',
             limitations='ACROS grain and any X100VI stage this processor lacks omitted; no ACROS reference image compared')
KEEP = ('neutral_L', 'neutral_chroma_max', 'saturation', 'separation', 'shadow_contrast', 'midtone_contrast',
        'highlight_compression', 'black', 'white', 'black_clip', 'white_clip', 'ramp_monotonic', 'pixels_sha256')


def stages(row):
    mono = list(row['chroma']) == [0, 0, 0, 0]
    return dict(gain_source=row['gain_source'], matrix=list(row['matrix']), chroma=list(row['chroma']),
                luma_bounds=list(row['bounds']), curve_ends=[row['points'][0], row['points'][1], row['points'][-1]],
                monochrome=mono, color_stages='matrix (filter), chroma zero' if mono else 'matrix, chroma 2x2, luma bands',
                tone_stages=f"brightness gain table (source {row['gain_source']}), combined tone curve (28 points)")


def scene(slug):
    a, b = measure('m52-a-' + slug), measure('m52-b-' + slug)
    return dict(after={k: a[k] for k in KEEP} if a else None,
                before={k: b[k] for k in KEEP} if b else None,
                before_identical=bool(a and b and a['pixels_sha256'] == b['pixels_sha256']))


def main():
    rows = {r['slug']: r for r in film_sources.all_rows()}
    curve_ids = {r['slug']: r.get('curve_id') for r in film_sources.stock_rows()}
    films = []
    for value, name in STOCK_NAMES.items():
        slug = film_sources.STOCK_SLUGS[value]
        mono = value in (5, 7, 8, 9, 10)
        classes = ['functionally implemented', 'emulator verified (stock execution)', 'visually characterized', NO_HARDWARE]
        limits = 'X-E2 sensor data under emulation; '
        if value == 5:
            limits += 'Sepia tint words uploaded but not applied by the still model: renders as MONOCHROME (known gap)'
            classes[1] = 'emulator partial (tint not reproduced)'
        else:
            limits += 'one DR slot curve per film recorded'
        films.append(dict(name=name, value=value, slug=slug, origin='stock', base=None, curve_id=curve_ids[slug],
                          calibration=STOCK['calibration'], provenance=STOCK['provenance'], **stages(rows[slug]),
                          monochrome_behavior='zero chroma; filter by matrix' if mono else 'color',
                          limitations=limits, accuracy=classes, scene=scene(slug)))
    profiles = {p['enum']: p for p in film_processing_mod.recipes_source()[1]}
    for film in film_assets.load():
        profile = profiles[film.value]
        info = ADDED.get(film.slug) or dict(source=None, **ACROS)
        acros = film.slug.startswith('acros')
        changed = 'transfer' in profile
        classes = ['functionally implemented', 'emulator verified (native picker, scene capture)', 'visually characterized',
                   'original approximation', NO_HARDWARE]
        if changed:
            classes.insert(3, 'transfer method quantitatively compared (held-out shared films, film-stage model and emulator)')
        if film.slug == 'neutral':
            classes = ['functionally implemented (card film base only)', 'original approximation', NO_HARDWARE]
        films.append(dict(name=film.label, value=film.value, slug=film.slug, origin='added', base=None, picker=film.visible,
                          x100vi_source=info.get('source'),
                          calibration='X70 camera calibration (Jake)' if film.slug == 'classic-neg' else 'none on X100T',
                          provenance=info['provenance'], limitations=info['limitations'], **stages(profile),
                          monochrome_behavior='zero chroma; X100T filter matrix' if acros else 'color',
                          changed_in_m52=changed, accuracy=classes, scene=scene(film.slug) if film.visible else None))
    films.append(dict(name='Card films 200-215', value='24-39', slug='card', origin='card',
                      base='any stock or added slug (default provia); unknown bases refused',
                      provenance="FUJIMOD/FILMS/2nn.JSN, Jake's schema; groups present replace the base's",
                      limitations='per-channel curves parsed and ignored; icon fixed; a base-only file equals its base',
                      accuracy=['functionally implemented', 'emulator verified (M50 base identity; M52 bases eterna, classic-neg)',
                                "accuracy is the file author's", NO_HARDWARE]))
    visible = [f for f in film_assets.load() if f.visible]
    out = dict(schema='x100t-film-inventory-1', milestone='M52', native_picker=film_assets.picker_order(film_assets.load()),
               counts=dict(stock=11, added_in_picker=len(visible), added_editor_only=len(film_assets.load()) - len(visible),
                           card_slots=16),
               films=films)
    OUT.write_text(json.dumps(out, indent=1))
    print(len(films), out['counts'])


if __name__ == '__main__':
    main()
