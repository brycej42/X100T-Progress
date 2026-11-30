# SPDX-License-Identifier: GPL-2.0-or-later
"""M26 Gate 4: end-to-end recipe recall in the X100T emulator, using files written by the host recipe editor.

Two card layouts are built with src/x100t_dev/recipe_editor.py and exported with CardLayout.card_spec():

  editor-singles: the same values as the hand-written reports/native-recipes/singles.json (Velvia plus one tone
                  per slot). Differential oracle: recalling slot k must leave the emulator in exactly the state
                  recorded by the earlier hand-written-file run reports/custom-run/tone-key{k} (store.readback),
                  with all seven recipes assigned and loaded.
  editor-mixed:   four recipes with distinct native films and dynamic ranges but no ISO. At the default live ISO
                  stock's menu rule disables DR200/DR400, so those recalls are refused and rolled back
                  (transactional-refusal evidence: the readback is the stock slot's own film); DR100 applies.
  editor-iso:     the same films with an ISO that stock allows for each DR (DR200 >= ISO 400, DR400 >= ISO 800),
                  so film and DR reach stock; slot 5 (DR400 at ISO 500) is a deliberate refusal.

Every run is a real emulated boot of the existing build (reports/custom-run/build7) through the existing
custom_run harness, recalling a slot by native keys. Host only; no camera; no firmware change.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, 'src')
from x100t_dev import recipe_editor as E
from x100t_dev.custom_run import OUT, batch, select, text

PROV = Path('reports/m26-prov/recipe-recall')
SINGLES = [dict(color=2), dict(color=-2), dict(sharpness=2), dict(highlight=2), dict(shadow=-2),
           dict(high_iso_nr=2), dict()]
MIXED = [dict(film_simulation='Classic Chrome', dynamic_range='DR400'),
         dict(film_simulation='Pro Neg. Hi', dynamic_range='DR200'),
         dict(film_simulation='Monochrome', dynamic_range='DR100'),
         dict(film_simulation='Astia', dynamic_range='DR400')]
ISO_SET = [dict(film_simulation='Classic Chrome', dynamic_range='DR400', iso=800),
           dict(film_simulation='Pro Neg. Hi', dynamic_range='DR200', iso=400),
           dict(film_simulation='Astia', dynamic_range='DR400', iso=1600),
           dict(film_simulation='Velvia', dynamic_range='DR200', iso=3200),
           dict(film_simulation='Monochrome', dynamic_range='DR400', iso=500)]


def layouts():
    singles = E.CardLayout(PROV / 'editor-singles-card')
    for k, extra in enumerate(SINGLES, 1):
        singles.save(k, 'C%d.JSN' % k, E.Recipe(name='T', film_simulation='Velvia', **extra))
    mixed = E.CardLayout(PROV / 'editor-mixed-card')
    for k, extra in enumerate(MIXED, 1):
        mixed.save(k, 'M%d.JSN' % k, E.Recipe(name='M%d' % k, **extra))
    iso = E.CardLayout(PROV / 'editor-iso-card')
    for k, extra in enumerate(ISO_SET, 1):
        iso.save(k, 'I%d.JSN' % k, E.Recipe(name='I%d' % k, **extra))
    specs = {}
    for name, card in (('editor-singles', singles), ('editor-mixed', mixed), ('editor-iso', iso)):
        path = PROV / ('%s.json' % name)
        path.write_text(json.dumps(card.card_spec()))
        specs[name] = path
    return specs


def main(workers=4, only=None):
    PROV.mkdir(parents=True, exist_ok=True)
    specs = layouts()
    built = OUT / 'build7'
    jobs = [('m26-ed-key%d' % k, ('--media', built, '--recipe-card', str(specs['editor-singles']), '--lamps',
                                  '--drive', text(select(k)))) for k in range(1, 8)]
    jobs += [('m26-ed-mix%d' % k, ('--media', built, '--recipe-card', str(specs['editor-mixed']), '--lamps',
                                   '--drive', text(select(k)))) for k in range(1, len(MIXED) + 1)]
    jobs += [('m26-ed-iso%d' % k, ('--media', built, '--recipe-card', str(specs['editor-iso']), '--lamps',
                                   '--drive', text(select(k)))) for k in range(1, len(ISO_SET) + 1)]
    # Shots at ISO 2500 and above stop at the unmodeled 0xfff30004 (CLAUDE_HANDOFF.md); slot 4 (ISO 3200) is also
    # recalled without a shot. The shot run m26-ed-iso4 is kept as evidence of that limitation.
    jobs += [('m26-ed-iso4-noshot', ('--media', built, '--recipe-card', str(specs['editor-iso']), '--lamps',
                                     '--shots', 0, '--drive', text(select(4))))]
    if only:
        jobs = [j for j in jobs if j[0].startswith(only)]
    batch(jobs, workers)


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 4, sys.argv[2] if len(sys.argv) > 2 else None)
