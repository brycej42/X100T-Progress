# SPDX-License-Identifier: GPL-2.0-or-later
"""M86 section 12 (X100T_M86_RECIPES.md; M85's recipe_runs.py extended to C2, C4, C5 and C6 and to EDIT/SAVE of a slot
holding a partial favorite): M79's card (reports/m79-prov/vignette/cards/vignette.json, read only: B_ROLL "Rolloff",
Velvia, "vignette weak, rolloff strong", a partial recipe), proposed default build, approved emulator, native keys.

  m86-rcp-favN      apply B, FAVORITE RECIPES CN, VIGNETTE OFF, SELECT CUSTOM SETTING CN, shot (expect Velvia, WEAK)
  m86-rcp-editN     apply B, FAVORITE RECIPES CN, VIGNETTE MEDIUM, EDIT/SAVE CUSTOM SETTING CN (SAVE CURRENT
                    SETTINGS), VIGNETTE OFF, SELECT CN, shot (Velvia, WEAK: a favorite is a reference and
                    stays in charge of its slot until REMOVE FROM CN, M24 and M50; the first text here wrongly
                    expected MEDIUM)
  m86-rcp-saveN     apply B, FAVORITE RECIPES CN, VIGNETTE OFF; card and memory saved (--save-media), halted
  m86-rcp-coldN     stage b: m86-rcp-saveN's media booted cold, SELECT CN, shot (expect Velvia, WEAK)

N = 2, 4, 5, 6 (M85 exercised C1, C3, C7; C2 in M83 and again here).

    python reports/m86_tools/recipe_runs.py [--stage a|b] [--workers N]
    python reports/m86_tools/recipe_runs.py summary      (-> reports/m86-prov/recipes/summary.json)"""
import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m86_tools import DEV, PROV  # noqa: E402  (installs the write guard)

sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m47_tools.runs import run  # noqa: E402
from m49_tools.runs import recipes  # noqa: E402
from m50_tools.runs import favorite  # noqa: E402
from m79_tools.vignette_runs import media  # noqa: E402
from x100t_dev.custom_run import CREATIVE_ROW, save, select, text, vignette  # noqa: E402

CARD = DEV / 'reports/m79-prov/vignette/cards/vignette.json'
RUNS = DEV / 'reports/custom-run'
SLOTS = (2, 4, 5, 6)


def peek():
    from x100t_dev import still_effects
    _, s = still_effects.build()
    f = PROV / 'recipes' / 'peek.json'
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps([['0x5f2600', '0x40'], ['0x5f0e80', '0x20'], ['0x5f2000', '0x40'], ['0x5f2a00', '0x100'],
                             [hex(s['x100t_fx_vignette']), '0x10']]) + '\n')
    return ('--peek', f)


def jobs(stage):
    p = peek()
    base = (*media(), '--chart', *p, '--recipe-card', CARD)
    if stage == 'b':
        return [(f'm86-rcp-cold{n}', ('--media', RUNS / f'm86-rcp-save{n}', '--chart', *p, '--drive', text(select(n))))
                for n in SLOTS]
    out = []
    for n in SLOTS:
        assign = recipes(1) + favorite(n)
        out.append((f'm86-rcp-fav{n}', (*base, '--drive', text(assign + vignette(0, CREATIVE_ROW) + select(n)))))
        out.append((f'm86-rcp-edit{n}', (*base, '--drive', text(assign + vignette(2, CREATIVE_ROW) + save(n) +
                                                                 vignette(0, CREATIVE_ROW) + select(n)))))
        out.append((f'm86-rcp-save{n}', (*base, '--save-media', '--halt', '--shots', 0,
                                         '--drive', text(assign + vignette(0, CREATIVE_ROW)))))
    return out


def summary():
    sys.path.insert(0, str(DEV / 'src'))
    from x100t_dev.metadata_audit import maker_note
    out = {}
    for n in SLOTS:
        for kind in ('fav', 'edit', 'save', 'cold'):
            name = f'm86-rcp-{kind}{n}'
            d = RUNS / name
            exit_ = (RUNS / f'{name}.exit').read_text().strip() if (RUNS / f'{name}.exit').exists() else None
            row = dict(exit=exit_)
            run_json = d / 'run.json'
            if run_json.exists():
                r = json.loads(run_json.read_text())
                peek = r.get('peek') or {}
                row['vignette_peek'] = next((v for k, v in peek.items() if k not in ('0x5f2600', '0x5f0e80', '0x5f2000', '0x5f2a00')), None)
                row['failure'] = r.get('failure')
            jpgs = sorted(d.glob('**/*.JPG'))
            if jpgs:
                b = jpgs[-1].read_bytes()
                try:
                    row['film_mode'] = hex(int.from_bytes(bytes.fromhex(maker_note(b)['0x1401'][2]), 'little'))
                except Exception as error:
                    row['film_mode'] = f'unread: {error}'[:80]
                row['jpeg'] = jpgs[-1].name
            out[name] = row
    target = PROV / 'recipes' / 'summary.json'
    target.write_bytes((json.dumps(out, indent=1) + '\n').encode())
    for k, v in out.items():
        print(k, v)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', nargs='?', default='a')
    parser.add_argument('--workers', type=int, default=3)
    args = parser.parse_args()
    if args.stage == 'summary':
        summary()
        return
    planned = jobs(args.stage)
    # A finished run (exit 0) is kept; an interrupted one is moved to m86/attempts by hand first.
    done = [j[0] for j in planned if (RUNS / f'{j[0]}.exit').exists() and (RUNS / f'{j[0]}.exit').read_text().strip() == '0']
    planned = [j for j in planned if j[0] not in done]
    print('kept', done, flush=True)
    with ThreadPoolExecutor(min(args.workers, len(planned))) as pool:
        for name, code in pool.map(run, planned):
            print(name, code, flush=True)


if __name__ == '__main__':
    main()
