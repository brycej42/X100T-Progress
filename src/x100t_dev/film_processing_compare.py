# SPDX-License-Identifier: GPL-2.0-or-later
"""Compare adapter runs: register differences, model prediction and rendered response.

Reads run.json from each scenario. Writes register-comparison.json. Renders use Jake's
film_stage model on one synthetic input, so they show the model responding to the
words. They are not X100T color measurements.
"""
import argparse
import json
from pathlib import Path

from emulator import film_stage
import numpy as np

from .film_capture import PATCHES
from .film_processing_mod import GENERATED

ROOT = Path(__file__).resolve().parents[4]
RUNS = ROOT / '.tools/x100t-dev/reports/film-processing/runs'
OUTPUT = ROOT / '.tools/x100t-dev/reports/film-processing/register-comparison.json'
# Stock's executed chroma order for the two rows (see stock_film_model.film_words).
CHROMA_ORDER = (0, 1, 3, 2)
UNITY = 0xff
UNITY_WORDS = range(0x304, 0x330, 4)
GROUPS = (('color matrix', 0x400, 0x418), ('tone curve', 0x500, 0x540), ('chroma', 0x604, 0x60c),
          ('luma bands', 0x640, 0x658), ('gain table', 0x300, 0x330))


def profiles():
    return {row['enum']: row for row in json.loads(GENERATED.read_text())['profiles']}


def predicted(recipe):
    """Expected film words from the recipe, through Jake's encoder."""
    matrix = recipe['matrix']
    chroma = [recipe['chroma'][i] for i in CHROMA_ORDER]
    pairs = list(zip(recipe['corrections'], recipe['gains']))
    expected = film_stage.encode([matrix[0:3], matrix[3:6], matrix[6:9]], recipe['segments'], recipe['points'],
                                 chroma, recipe['bounds'], pairs)
    if recipe['gain_source'] == UNITY:
        expected.update({offset: 0x02000200 for offset in UNITY_WORDS})
    return expected


def words(table):
    return {int(k, 16): int(v, 16) for k, v in table.items()}


def difference(before, after):
    return {hex(k): [hex(before.get(k, 0)), hex(after.get(k, 0))]
            for k in sorted(set(before) | set(after)) if before.get(k) != after.get(k)}


def group(offset):
    return next((name for name, low, high in GROUPS if low <= offset < high), 'other')


def compare_run(run, recipe):
    before, after = words(run['provia_words']), words(run['selected_words'])
    model = predicted(recipe)
    mismatches = {hex(k): [hex(v), hex(after.get(k, 0))] for k, v in model.items() if after.get(k) != v}
    changed = difference(before, after)
    by_group = {}
    for offset in changed:
        name = group(int(offset, 16))
        by_group[name] = by_group.get(name, 0) + 1
    upload = words(run['uploaded'])
    return dict(changed=changed, changed_by_group=by_group, model_words=len(model), model_mismatches=mismatches,
                uploaded_words=len(upload), uploaded_mismatches=sum(after.get(k) != v for k, v in upload.items()),
                unexpected={k: v for k, v in changed.items() if int(k, 16) not in model})


def linear_patches():
    """The synthetic patch colors as model input, 12-bit curve-input units."""
    values = np.asarray(PATCHES, float) / 255.0
    return (values ** 2.2 * 2000).reshape(1, -1, 3)


def render(registers):
    y, cb, cr = film_stage.render(registers, linear_patches())
    return dict(y=np.round(y[0], 2).tolist(), chroma=np.round(np.hypot(cb[0], cr[0]), 2).tolist())


def jpeg_chroma(patches):
    values = np.asarray(patches, float)
    return (values.max(1) - values.min(1)).round(2).tolist()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', type=Path, default=RUNS / 'eterna')
    parser.add_argument('--film', type=int, default=14)
    args = parser.parse_args()
    run = json.loads((args.run / 'run.json').read_text())
    result = compare_run(run, profiles()[args.film])
    provia, film = render(words(run['provia_words'])), render(words(run['selected_words']))
    result.update(film=args.film, model_render=dict(provia=provia, film=film), failure=run['failure'],
                  hooks=run.get('after_photo') or run.get('after_select'))
    if 'selected_photo' in run:
        result['jpeg'] = dict(provia=run['provia_photo'], film=run['selected_photo'],
                              provia_chroma=jpeg_chroma(run['provia_photo']['patches']),
                              film_chroma=jpeg_chroma(run['selected_photo']['patches']))
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    target = OUTPUT.with_name(f'register-comparison-{args.film}.json')
    target.write_text(json.dumps(result, indent=1))
    print(json.dumps({k: result[k] for k in ('changed_by_group', 'model_words', 'model_mismatches', 'unexpected',
                                             'uploaded_words', 'uploaded_mismatches')}, indent=0))
    print('provia chroma', provia['chroma'])
    print('film chroma  ', film['chroma'])


if __name__ == '__main__':
    main()
