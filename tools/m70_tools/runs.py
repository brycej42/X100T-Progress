# SPDX-License-Identifier: GPL-2.0-or-later
"""M70: experimental-emulator run definitions for the photographic suite (X100T_M70_PHOTOGRAPHIC_TEST_SUITE.md).

    python reports/m70_tools/runs.py setup QUAL_DIR GROUP     # NAME-steps/-stage/-args.txt, run-one.sh, GROUP.txt

Every run is stock X100T 1.11 (stage A) or the M67 plan (stage G) on experimental build 4 through
experimental/m63_loader/run.py, with a scene from reports/m70-prov/scenes fed to the capture sensor (--sensor-scene).
Fixed: camera clock 2026-10-25T09:00:00 (run.py), manual exposure (default 1/125 s f/8, inside the 1/15-1/500 range
M69 qualified), ISO 200, AWB as booted, PROVIA unless a run selects a film. One setting changes per paired run.
Menus: SHOOTING MENU 2 rows 0 ND, 3 HIGHLIGHT TONE, 4 SHADOW TONE, 5 NOISE REDUCTION (M68 m68-n-menu)."""
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
SCENES = DEV / 'reports/m70-prov/scenes'
D, OK, BACK = 'P:selector.down::4', 'P:menu_ok_button', 'P:disp_back_button'
SHOT = ['SHOT', 'R:100', 'SAVE']
M125 = ['S:shutter_speed_dial:125', 'S:aperture_ring:8']
FIELDS = ['PEEK:0xca2d34:4', 'PEEK:0xca2d38:4', 'PEEK:0xca2b90:4']
DUMP = 'DUMP:0:0x20000000'


# M65 shooting picker order (reports/m65_tools/raw_matrix.py SHOOTING_ORDER) and its FINE+RAW > FILM SIMULATION path
SHOOTING_ORDER = [0, 3, 1, 13, 12, 11, 14, 15, 16, 17, 18, 20, 21, 22, 23, 7, 9, 8, 10, 5]
FINE_RAW = [OK, D, D, D, OK, D, D, OK]
FILMS = {0: 'provia', 3: 'velvia', 1: 'astia', 13: 'chrome', 12: 'neghi', 11: 'negstd', 14: 'eterna', 15: 'classicneg',
         16: 'bleach', 17: 'nostalgic', 18: 'reala', 20: 'acros'}


def film(value):
    return FINE_RAW + [D, D, OK] + [D] * SHOOTING_ORDER.index(value) + [OK, BACK, 'R:50', 'PEEK:0xca278c:4']  # film field (M65 PEEKS)


def tab2(row, n):
    """SHOOTING MENU 2 row `row`: open, move n (positive = up = harder / higher), OK, BACK."""
    way = 'up' if n > 0 else 'down'
    return ([OK, 'P:selector.left::4', D, 'P:selector.right::4'] + [D] * row + [OK, 'R:50'] +
            [f'P:selector.{way}::4'] * abs(n) + ['R:50', OK, 'R:50', BACK, 'R:50'])


def iso(n):
    """SHOOTING MENU 1 row 1 ISO popup, n steps up from the booted ISO 200 (M68 ISO helper)."""
    return [OK, D, OK, 'R:50'] + ['P:selector.up::4'] * n + ['R:50', OK, 'R:50', BACK, 'R:50']


def shot(scene, settings, stage='A', extra=(), exposure=M125, post=()):
    return stage, scene, ['R:100'] + list(exposure) + list(settings) + FIELDS + ['R:100'] + list(extra) + SHOT + list(post)


ISP_DEVS = [f'DEV:{n}' for n in ('exr2-isp-still-processor', 'exr2-isp-prefilter', 'exr2-isp-raw-conversion',
                                 'exr2-isp-raw-statistics', 'fe80-parameter-processing', 'exr2-fe80-program-upload',
                                 'image-combination', 'exr2-isp-image-transfer')]


# 1/125 f/8 clips 46 % of m70-tone (m70-t-hl+0); 1/500 f/8 (two stops less) keeps the highlight ramp below clipping
M500 = ['S:shutter_speed_dial:500', 'S:aperture_ring:8']


GROUPS = {
    # Track A: stock HIGHLIGHT / SHADOW TONE on the tone scene and the composed scene
    'tone': {**{f'm70-t-hl{n:+d}': shot('m70-tone', tab2(3, n) if n else []) for n in (-2, -1, 0, 1, 2)},
             **{f'm70-t-sh{n:+d}': shot('m70-tone', tab2(4, n)) for n in (-2, -1, 1, 2)},
             'm70-t-hl0-repeat': shot('m70-tone', []),
             **{f'm70-t-nat-hl{n:+d}': shot('m70-nature', tab2(3, n) if n else []) for n in (-2, 0, 2)},
             **{f'm70-t-nat-sh{n:+d}': shot('m70-nature', tab2(4, n)) for n in (-2, 2)}},
    # Track A at 1/500 s: the highlight end of the curve without clipping
    'tone500': {**{f'm70-t5-hl{n:+d}': shot('m70-tone', tab2(3, n) if n else [], exposure=M500) for n in (-2, -1, 0, 1, 2)},
                **{f'm70-t5-sh{n:+d}': shot('m70-tone', tab2(4, n), exposure=M500) for n in (-2, 2)}},
    # Track D: every stock and added film on the two held-out scenes (M52 never used them), M67 plan, 1/500 s
    'film': {**{f'm70-f-{sc[4:]}-{nm}': shot(sc, film(v), stage='G', exposure=M500)
                for sc in ('m70-tone', 'm70-nature') for v, nm in FILMS.items()},
             'm70-f-tone-provia-stock': shot('m70-tone', film(0), exposure=M500)},
    # Tracks A/B: the ISP programming each setting reaches, read (fingerprints only) after the shot
    'isp': {f'm70-i-{nm}': shot('m70-tone', st, exposure=M500, post=ISP_DEVS)
            for nm, st in (('base', []), ('nr-2', tab2(5, -2)), ('nr+2', tab2(5, 2)), ('hl-2', tab2(3, -2)),
                           ('hl+2', tab2(3, 2)), ('sh+2', tab2(4, 2)))},
    # the remaining HIGHLIGHT / SHADOW values for the complete stock gain-table words
    'isp2': {f'm70-i-{nm}': shot('m70-tone', st, exposure=M500, post=ISP_DEVS[:1])
             for nm, st in (('hl-1', tab2(3, -1)), ('hl+1', tab2(3, 1)), ('sh-2', tab2(4, -2)), ('sh-1', tab2(4, -1)),
                            ('sh+1', tab2(4, 1)))},
    # Track F: shutter integration from linear RAF samples on the flat field, FINE+RAW, PROVIA, f/8
    'shutter': {f'm70-s-{sp}': shot('m70-flat', film(0), exposure=[f'S:shutter_speed_dial:{sp}', 'S:aperture_ring:8'])
                for sp in (30, 60, 125, 250, 500, 1000)},
    # Track B: stock NOISE REDUCTION -2..+2 on the noise and detail scenes, ISO 200 and ISO 3200
    'nr': {**{f'm70-n-nr{n:+d}': shot('m70-noise', tab2(5, n) if n else []) for n in (-2, -1, 0, 1, 2)},
           **{f'm70-n-det-nr{n:+d}': shot('m70-detail', tab2(5, n) if n else []) for n in (-2, 0, 2)},
           **{f'm70-n-iso-nr{n:+d}': shot('m70-noise', iso(8) + (tab2(5, n) if n else [])) for n in (-2, 0, 2)}},
    # Tracks A/B trace: full-DRAM dumps (read only) around a no-change menu pass, a +2 change and its revert, so a
    # derived representation shows as words that change with the setting and revert with it (reports/m70_tools/trace.py)
    'trace': {f'm70-x-{name}': ('A', 'm70-tone', ['R:100', DUMP, 'R:50', DUMP] + tab2(row, 0) + [DUMP] + tab2(row, 2) +
                                [DUMP] + tab2(row, -2) + [DUMP] + FIELDS)
              for name, row in (('hl', 3), ('sh', 4), ('nr', 5))},
}


RUN_ONE ="""#!/bin/sh
# M70: one experimental run by name; stage from NAME-stage.txt, runner arguments from NAME-args.txt
cd <HOME>/Documents/Fuji-X100T/m59-experimental && . ./m60/env60.sh >/dev/null 2>&1
P=<DEV>; Q=m60/{qual}; n=$1
st=$(tr -d '\\r\\n' < "$Q/$n-stage.txt"); plan=""; [ "$st" = G ] && plan="--plan $P/reports/m67-prov/plan-final"
args=$(tr -d '\\r' < "$Q/$n-args.txt"); steps=$(tr -d '\\r' < "$Q/$n-steps.txt")
python $P/experimental/m63_loader/run.py "$Q/$n" --stage $st $plan --code-buffer-commit --picture $Q/scene-$n.bmp $args $steps > "$Q/$n.log" 2>&1
echo "$n rc $?"
"""
BATCH = """#!/bin/sh
Q=<HOME>/Documents/Fuji-X100T/m59-experimental/m60/{qual}
i=0
for n in $(cat $Q/$1 | tr -d '\\r'); do sh $Q/run-one.sh $n & i=$((i+1)); if [ $((i%4)) -eq 0 ]; then wait; fi; done; wait
"""


def setup(qual, group):
    import shutil
    qual = Path(qual)
    qual.mkdir(parents=True, exist_ok=True)
    (qual / 'run-one.sh').write_bytes(RUN_ONE.format(qual=qual.name).encode())
    (qual / 'batch.sh').write_bytes(BATCH.format(qual=qual.name).encode())
    for name, (stage, scene, steps) in GROUPS[group].items():
        shutil.copyfile(SCENES / f'{scene}.bmp', qual / f'scene-{name}.bmp')
        (qual / f'{name}-stage.txt').write_bytes(stage.encode() + b'\n')
        (qual / f'{name}-args.txt').write_bytes(f'--sensor-scene m60/{qual.name}/scene-{name}.bmp\n'.encode())
        (qual / f'{name}-steps.txt').write_bytes((' '.join(steps) + '\n').encode())
    (qual / f'{group}.txt').write_bytes(('\n'.join(GROUPS[group]) + '\n').encode())
    print(len(GROUPS[group]), 'runs in', qual)


if __name__ == '__main__':
    setup(sys.argv[2], sys.argv[3])
