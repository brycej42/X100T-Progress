# SPDX-License-Identifier: GPL-2.0-or-later
"""M86 section 3 (X100T_M86_RAW_CONVERSION.md, B-28): RAW CONVERSION on the experimental runner, which carries the
upstream JPEG-decoder correction the approved emulator lacks (b8b196406; see raw_decoder_check below and
tests/test_m86_raw_conversion.py). Jobs go to m60/qual80 as m86-cv-*; run them with m59-experimental/m86/queue.sh.

Source: the M68 scene RAF (reports/custom-run/m52-c-raw-l32: test_chart.film_scene at the approved emulator's sensor,
FINE+RAW L 3:2 ETERNA, no effects) placed unmodified on the card with its JPEG, as X100T_M68_RAW_CONVERSION_EFFECTS.md.
Route: M68's (playback, RAW CONVERSION, optional FILM SIMULATION pick, Q, the mod's pass seen through its RUNS word,
OK STORE, until the converted JPEG is on the card, SAVE), with every task stack peeked three times: P0 on the playback
frame before RAW CONVERSION opens, P1 on the developed preview before OK, P2 once the JPEG is on the card. A stock run
(stage A, no mod) waits R:100 at the preview instead of the mod's word (M85: OK within ~1.2 G ticks of the preview).

Sets (build 10 unless named):
  m86-cv-A-b10, m86-cv-A-b11   stock firmware, AS SHOT
  m86-cv-G-E                   the proposed default plan (m84-prov/plan-m84-thumb-pb1) with effect E (M67/M68 values;
                               M86 adds VIGNETTE STRONG, SMOOTH SKIN STRONG, and 'every' = M67's combined + both)
  m86-cv-G-b11-off/-every      the same on build 11
  m86-cv-F-off/-every          the framing plan (m85-prov/plan-m85-framing)
  m86-cv-film-K                the default plan without effects, FILM SIMULATION picker row K (0-19: the eleven stock
                               films, then RAW_ORDER's nine added films)

    python reports/m86_tools/conv_runs.py write
    python reports/m86_tools/conv_runs.py summary    (-> reports/m86-prov/conversion/summary.json)"""
import hashlib
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m86_tools import DEV, PROV  # noqa: E402  (installs the write guard)
from m65_tools.raw_matrix import D, OK, PEEKS, RAW_ORDER, words  # noqa: E402
from m66_tools.conv_effects import fxsets  # noqa: E402
from m67_tools.conv_matrix import EFFECTS as M67, FX, RAW  # noqa: E402

X = DEV.parents[2] / 'm59-experimental'
Q = X / 'm60/qual80'
SCENES = X / 'm86/scenes'
PICTURE = X / 'm85/scenes/framing-chart.bmp'
SOURCE = DEV / 'reports/custom-run/m52-c-raw-l32'
DEFAULT, FRAMING = 'm84-prov/plan-m84-thumb-pb1', 'm85-prov/plan-m85-framing'
U = 'P:selector.up::4'
STACKS = 'PEEK:0xd65300:0x4e800'
ACROS, ETERNA_ROW = 20, 11
VIGNETTE, SKIN = 22, 23
EVERY = dict(M67['combined'][0]); EVERY.update({VIGNETTE: 3})          # SMOOTH SKIN separately (face region needed)
EFFECTS = {name: (values, film == ACROS) for name, (values, film, _) in M67.items() if name != 'combined'}
EFFECTS.update({'vignette': ({VIGNETTE: 3}, False), 'skin': ({SKIN: 2}, False), 'every': (EVERY, False),
                'every-skin': ({**EVERY, SKIN: 2}, False),
                'grain-ws': ({0: 1, 1: 0}, False), 'grain-wl': ({0: 1, 1: 1}, False), 'grain-ss': ({0: 2, 1: 0}, False),
                'acros-off': ({}, True), 'acros-grain': ({0: 2, 1: 1}, True), 'acros-grain-ss': ({0: 2, 1: 0}, True)})
# M86 section 13: the grain layer by ROUGHNESS (1 WEAK, 2 STRONG) and SIZE (0 SMALL, 1 LARGE), on ETERNA and ACROS;
# 'grain' (M67's STRONG LARGE) completes the four.


def picker_rows(row):
    """FILM SIMULATION's picker for this RAF opens on ETERNA's row (11: the eleven stock keys, then RAW_ORDER)."""
    return [D, D, OK] + ([D] * (row - ETERNA_ROW) if row >= ETERNA_ROW else [U] * (ETERNA_ROW - row)) + PEEKS + [OK]


def steps(mod, row=None):
    out = ['R:100', 'P:playback_button', 'R:50', STACKS] + PEEKS + [OK, OK, 'R:200']
    if row is not None:
        out += picker_rows(row)
    if mod:
        out += ['P:quick_menu_button::4', 'WAITW:0x5f0004:1:4000', 'R:100', STACKS, FX, RAW] + PEEKS
    else:
        out += ['P:quick_menu_button::4', 'R:100', STACKS] + PEEKS
    return out + [OK, 'UNTILJPG:2:900', STACKS] + ([FX, RAW] if mod else []) + PEEKS + ['SAVE']


def jobs():
    out = {}
    out['m86-cv-A-b10'] = dict(stage='A', build='10', steps=steps(False), values=None)
    out['m86-cv-A-b11'] = dict(stage='A', build='11', steps=steps(False), values=None)
    for name, (values, acros) in EFFECTS.items():
        out[f'm86-cv-G-{name}'] = dict(stage='G', plan=DEFAULT, build='10', values=values,
                                       steps=steps(True, ETERNA_ROW + RAW_ORDER.index(ACROS) if acros else None))
    for name in ('off', 'every'):
        out[f'm86-cv-G-b11-{name}'] = dict(stage='G', plan=DEFAULT, build='11', values=EFFECTS[name][0], steps=steps(True))
        out[f'm86-cv-F-{name}'] = dict(stage='G', plan=FRAMING, build='10', values=EFFECTS[name][0], steps=steps(True))
    # The same on M86's proposed default (framing, playback icons, photo record) and build 12.
    for name, values, row in (('off', EFFECTS['off'][0], None), ('every', EFFECTS['every'][0], None), ('film-12', {}, 12)):
        out[f'm86-cv-M-{name}'] = dict(stage='G', plan='m86-prov/plan-m86-m86', build='12', values=values, steps=steps(True, row))
    for row in range(20):
        out[f'm86-cv-film-{row:02d}'] = dict(stage='G', plan=DEFAULT, build='10', values={}, steps=steps(True, row))
    return out


def write():
    SCENES.mkdir(parents=True, exist_ok=True)
    names = []
    for name, job in jobs().items():
        if (Q / name).exists():
            print('kept', name, '(already run)')
            continue
        args = [f'--card-file DCIM/100_FUJI/DSCF0001.RAF={(SOURCE / "DSCF0001.RAF").as_posix()}',
                f'--card-file DCIM/100_FUJI/DSCF0001.JPG={(SOURCE / "DSCF0001.JPG").as_posix()}', '--save-on-supply-off']
        if job['values'] is not None:
            fx = PROV / 'conversion' / f'{name}-FXSETS.BIN'
            fx.parent.mkdir(parents=True, exist_ok=True)
            fx.write_bytes(fxsets(job['values']))
            args.insert(0, f'--card-file FUJIMOD/FXSETS.BIN={fx.as_posix()}')
        files = {'stage': job['stage'], 'apo': 'OFF', 'build': job['build'], 'limit': '3600 900',
                 'steps': ' '.join(job['steps']), 'args': ' '.join(args)}
        if job['stage'] == 'G':
            files['plan'] = job['plan']
        for kind, text in files.items():
            (Q / f'{name}-{kind}.txt').write_bytes(f'{text}\n'.encode())
        shutil.copyfile(PICTURE, SCENES / f'scene-{name}.bmp')
        names.append(name)
    (X / 'm86/cv.txt').write_bytes(('\n'.join(names) + '\n').encode())
    print(len(names), 'jobs; list m86/cv.txt')


def stack_use(hexbytes, tasks):
    mem = bytes.fromhex(hexbytes)
    out = {}
    for tid, t in tasks.items():
        b = int(t['base'], 16) - 0xD65300
        n = 0
        while n < t['size'] and mem[b + n] == int(tid) & 0xff:
            n += 1
        out[tid] = t['size'] - n
    return out


def summary():
    tasks = json.loads((DEV / 'reports/m85-prov/stack/high-water.json').read_text())['tasks']
    sys.path.insert(0, str(DEV / 'src'))
    from x100t_dev.metadata_audit import maker_note
    result = {}
    for name in jobs():
        d = Q / name
        r = d / 'report.json'
        sup = Q / f'{name}.supervisor'
        lines = sup.read_text().strip().splitlines() if sup.exists() else []
        entry = dict(supervisor=lines[-1] if lines else None)
        if not r.exists():
            result[name] = dict(entry, missing=True)
            continue
        rep = json.loads(r.read_text())
        stacks = [stack_use(p['bytes'], tasks) for p in rep['peeks'] if p['address'] == '0xd65300']
        fx = [words(p['bytes']) for p in rep['peeks'] if p['address'] == '0x5f0000']
        raw = [words(p['bytes']) for p in rep['peeks'] if p['address'] == '0x5f17a0']
        jpgs = sorted(p for p in d.glob('**/*.JPG') if p.name != 'DSCF0001.JPG')
        out = []
        for j in jpgs:
            b = j.read_bytes()
            try:
                mode = int.from_bytes(bytes.fromhex(maker_note(b)['0x1401'][2]), 'little')
            except Exception:
                mode = None
            out.append(dict(name=j.name, bytes=len(b), sha256=hashlib.sha256(b).hexdigest(), film_mode=mode))
        entry.update(error=rep.get('error'), steps=[(s['step'], s.get('ticks')) for s in rep['steps']], jpegs=out,
                     stacks=dict(p0=stacks[0] if stacks else None, p1=stacks[1] if len(stacks) > 1 else None,
                                 p2=stacks[2] if len(stacks) > 2 else None),
                     runs=fx[-1][1] if fx else None,
                     marked=raw[-1][22] if raw else None, passes=(raw[-1][23] & 0xffff) if raw else None,
                     skipped=(raw[-1][23] >> 16) if raw else None,
                     lease=dict(status=fx[-1][31], acquires=fx[-1][35], skips=fx[-1][37], halo_lit=fx[-1][29],
                                chrome_pairs=fx[-1][10]) if fx else None)
        result[name] = entry
    target = PROV / 'conversion' / 'summary.json'
    target.write_bytes((json.dumps(result, indent=1) + '\n').encode())
    for k, v in result.items():
        if v.get('missing'):
            print(k, 'missing', v['supervisor'])
            continue
        print(k, v['error'], [(j['name'], j['bytes'], hex(j['film_mode'] or 0)) for j in v['jpegs']], v['passes'], v['skipped'],
              v['lease'] and v['lease']['skips'])


if __name__ == '__main__':
    {'write': write, 'summary': summary}[sys.argv[1]]()
