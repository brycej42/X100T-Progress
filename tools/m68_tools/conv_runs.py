# SPDX-License-Identifier: GPL-2.0-or-later
"""M68 Track A: RAW CONVERSION effects with the corrected completion harness (X100T_M68_RAW_CONVERSION_EFFECTS.md).
Experimental emulator (build 4) through experimental/m63_loader/run.py; mod from reports/m67-prov/plan-final (or a
diagnostic plan for the lease survey). Emulator only; no camera.

    python reports/m68_tools/conv_runs.py steps QUAL_DIR
    python reports/m68_tools/conv_runs.py check QUAL_DIR OUT.json

The M67 harness pressed OK (STORE) at a fixed instruction count after Q. Stock shows the developed preview with
OK STORE / BACK CANCEL only once development (and the mod's pass) is done; an earlier press is lost and the camera
waits at STORE until stock AUTO POWER OFF (2 minutes, m68-t-*). Here OK is pressed after WAITW sees the mod's RUNS
word (x100t_fx word 1) reach its next value, and 100 M instructions later; the screen at that point is recorded. A
UNTILJPG then runs until the converted JPEG is on the card
with a stable size, and the card is saved then (before stock AUTO POWER OFF).

Sets:
  m68-c-E   every effect of the M67 matrix on the camera's own FINE+RAW PROVIA shot (the emulator's flat field:
            experimental build 4 feeds EXR II sensors a 1x1 scene, so --picture never reaches a shot, m68-e-pic-*)
  m68-s-E   the M67 shot comparisons (deterministic effects), on plan-final of M67
  m68-r-E   a spatial camera-side scene: the RAF of the approved emulator's run m52-c-raw-l32 (test_chart.film_scene
            at 0.67 entering at the sensor; FINE+RAW L 3:2 ETERNA, no effects), placed unmodified on the card with its
            JPEG, developed AS SHOT (ETERNA: the m52 run shot film 14) or on ACROS for MONOCHROMATIC COLOR"""
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m65_tools.raw_matrix import D, OK, PEEKS, RAW_ORDER, pick, shooting, words  # noqa: E402
from m66_tools.conv_effects import fxsets  # noqa: E402
from m67_tools.conv_matrix import EFFECTS, STATS, WAITS, raw_data  # noqa: E402

DEV = Path(__file__).resolve().parents[2]
SCENE = DEV / 'reports/custom-run/m52-c-raw-l32'
Q = 'P:quick_menu_button::4'
UNTIL = 'UNTILJPG:2:900'
ETERNA, ACROS = 14, 20


def store(runs_after):
    """Q (develop), wait for the pass, settle, record, OK (STORE), run until the converted JPEG is on the card."""
    return [Q, f'WAITW:0x5f0004:{runs_after}:4000', 'R:100'] + PEEKS + [OK, UNTIL] + STATS + ['SAVE']


def scene_pick(film):
    """The scene RAF was shot on ETERNA (run.json readback film 14; drive ends FILM14), so its FILM SIMULATION picker
    opens on ETERNA's row (11), not PROVIA's: the target is RAW_ORDER.index(film) rows below it. The first scene
    matrix used pick(), which counts from PROVIA, and landed on film 12 (code 7) for ACROS; those runs are kept as
    m68-r-acros-pick1 and m68-r-mono-pick1."""
    return [D, D, OK] + [D] * RAW_ORDER.index(film) + PEEKS


def open_from_playback():
    return ['P:playback_button'] + PEEKS + [OK, OK, 'R:200'] + STATS


SCENE_EFFECTS = {
    'off': ({}, None),
    'chrome-weak': ({4: 1}, None), 'chrome-strong': ({4: 2}, None),
    'blue-weak': ({5: 1}, None), 'blue-strong': ({5: 2}, None),
    'halation-weak': ({2: 1}, None), 'halation-strong': ({2: 3}, None), 'halation-ultra': ({2: 4}, None),
    'clarity-p5': ({7: 5}, None), 'clarity-p3': ({7: 3}, None), 'clarity-m5': ({7: 10}, None),
    'negative': ({17: 1}, None), 'grain': ({0: 2, 1: 1}, None),
    'acros': ({}, ACROS), 'mono': ({18: 5, 19: 12}, ACROS),
}


def runs():
    out = {}
    for name, (values, film, deterministic) in EFFECTS.items():
        shot, _ = WAITS.get(name, (0, 0))
        steps = shooting(0) + ['SHOT'] + ([f'R:{shot}'] if shot else []) + open_from_playback() + pick(film) + [OK] + store(2)
        out[f'm68-c-{name}'] = (steps, values, False)
        if deterministic:
            out[f'm68-s-{name}'] = (shooting(film) + ['SHOT', 'R:%d' % max(shot, 100), 'P:playback_button', 'R:100'] + STATS + ['SAVE'], values, False)
    for name, (values, film) in SCENE_EFFECTS.items():
        steps = ['R:100'] + open_from_playback() + (scene_pick(film) + [OK] if film else []) + store(1)
        out[f'm68-r-{name}'] = (steps, values, True)
    return out


def write_steps(qual):
    qual.mkdir(parents=True, exist_ok=True)
    names = []
    for name, (steps, values, scene) in runs().items():
        (qual / f'{name}-steps.txt').write_text(' '.join(steps) + '\n')
        fx = qual / f'{name}-FXSETS.BIN'
        fx.write_bytes(fxsets(values))
        args = [f'--card-file FUJIMOD/FXSETS.BIN={fx.as_posix()}', '--save-on-supply-off']
        if scene:
            args += [f'--card-file DCIM/100_FUJI/DSCF0001.RAF={(SCENE / "DSCF0001.RAF").as_posix()}',
                     f'--card-file DCIM/100_FUJI/DSCF0001.JPG={(SCENE / "DSCF0001.JPG").as_posix()}']
        (qual / f'{name}-args.txt').write_text(' '.join(args) + '\n')
        names.append(name)
    (qual / 'conv-runs.txt').write_text('\n'.join(names) + '\n')
    print(len(names), 'runs')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def jpgs(report):
    saves = report.get('saves', [])
    return [f for f in saves[-1]['files'] if f['path'].endswith('.JPG')] if saves else []


def summary(qual, name):
    p = qual / name / 'report.json'
    if not p.exists():
        return dict(missing=True)
    r = json.loads(p.read_text())
    fx = [words(x['bytes']) for x in r['peeks'] if x['address'] == '0x5f0000']
    raw = [words(x['bytes']) for x in r['peeks'] if x['address'] == '0x5f17a0']
    waits = r.get('waits', [])
    written = next((w for w in waits if 'jpegs' in w), None)
    save = r.get('saves', [{}])[-1] if r.get('saves') else {}
    return dict(error=r.get('error'), wait=next((w for w in waits if 'address' in w), None), written=written,
                after_supply_off=save.get('after_supply_off', False),
                files=[(f['path'].rsplit('/', 1)[1], f['bytes']) for f in save.get('files', []) if f['path'].startswith('/DCIM')],
                runs=fx[-1][1] if fx else None, marked=raw[-1][22] if raw else None,
                passes=(raw[-1][23] & 0xffff) if raw else None, skipped=(raw[-1][23] >> 16) if raw else None,
                lease=dict(status=fx[-1][31], acquires=fx[-1][35], skips=fx[-1][37], check=fx[-1][38],
                           halo_lit=fx[-1][29], chrome_pairs=fx[-1][10]) if fx else None)


def check(qual, out):
    result = {}
    for name in (qual / 'conv-runs.txt').read_text().split():
        result[name] = summary(qual, name)
    Path(out).write_text(json.dumps(result, indent=1))
    for k, v in result.items():
        print(k, json.dumps(v)[:300])


if __name__ == '__main__':
    if sys.argv[1] == 'steps':
        write_steps(Path(sys.argv[2]))
    else:
        check(Path(sys.argv[2]), sys.argv[3])


# Lease survey runs (diagnostic plan reports/m68-prov/plan-lease, X100T_DIAGNOSTIC_LEASE; survey at the ELF's
# x100t_lease_survey, 0x5de920 in build m68-lease): the RAW CONVERSION of the scene RAF with HALATION and with
# CLARITY, and a shot with HALATION (the path whose lease is granted), each peeking the survey.
SURVEY = 'PEEK:0x5de920:0xc4'
LEASE_RUNS = {'m68-l-r-halation': 'm68-r-halation-strong', 'm68-l-r-clarity': 'm68-r-clarity-p5',
              'm68-l-c-halation': 'm68-c-halation'}


def write_lease_steps(qual):
    qual.mkdir(parents=True, exist_ok=True)
    all_runs = runs()
    for name, source in LEASE_RUNS.items():
        steps, values, scene = all_runs[source]
        steps = [s for s in steps]
        steps.insert(len(steps) - 1, SURVEY)
        steps = [x if x != 'PEEK:0x5f0000:0x200' else 'PEEK:0x5f0000:0x200 ' + SURVEY for x in steps]
        (qual / f'{name}-steps.txt').write_text(' '.join(steps) + '\n')
        fx = qual / f'{name}-FXSETS.BIN'
        fx.write_bytes(fxsets(values))
        args = [f'--card-file FUJIMOD/FXSETS.BIN={fx.as_posix()}', '--save-on-supply-off']
        if scene:
            args += [f'--card-file DCIM/100_FUJI/DSCF0001.RAF={(SCENE / "DSCF0001.RAF").as_posix()}',
                     f'--card-file DCIM/100_FUJI/DSCF0001.JPG={(SCENE / "DSCF0001.JPG").as_posix()}']
        (qual / f'{name}-args.txt').write_text(' '.join(args) + '\n')
    (qual / 'lease-runs.txt').write_text('\n'.join(LEASE_RUNS) + '\n')
