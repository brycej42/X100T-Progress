# SPDX-License-Identifier: GPL-2.0-or-later
"""M68 Track C: stock exposure controls on the experimental emulator (X100T_M68_ISO_EXPOSURE.md).
Experimental emulator (build 4) through experimental/m63_loader/run.py; native controls only (S: set a physical
control's catalog position, P: press). Stage A runs are stock with no mod; stage G runs replay the M67 plan.
Emulator only; no camera.

    python reports/m68_tools/exposure.py steps QUAL_DIR
    python reports/m68_tools/exposure.py check QUAL_DIR OUT.json

Each run sets the dials, takes one FINE JPEG of the reference scene and saves the card. Measured: EXIF ExposureTime,
FNumber, ISO, ExposureBiasValue, ExposureProgram, the JPEG's mean luminance and clipped fractions, and the steps'
screens. A dial position the emulator accepts but whose effect never reaches EXIF or pixels is reported as such."""
import json
import sys
from pathlib import Path

D, OK, BACK = 'P:selector.down::4', 'P:menu_ok_button', 'P:disp_back_button'
SHOT = ['SHOT', 'R:100', 'SAVE']


def ISO(n, way):
    return (['S:shutter_speed_dial:125', 'S:aperture_ring:8', OK, D, OK, 'R:50'] + [f'P:selector.{way}::4'] * n +
            ['R:50', OK, 'R:50', BACK, 'R:50'])


# (name, stage, settings)
RUNS = [
    ('auto', 'A', []),
    ('p-ec-plus2', 'A', ['S:exposure_compensation_dial:+2']),
    ('p-ec-minus2', 'A', ['S:exposure_compensation_dial:−2']),
    ('m-125-f2', 'A', ['S:shutter_speed_dial:125', 'S:aperture_ring:2']),
    ('m-125-f8', 'A', ['S:shutter_speed_dial:125', 'S:aperture_ring:8']),
    ('m-125-f16', 'A', ['S:shutter_speed_dial:125', 'S:aperture_ring:16']),
    ('m-15-f8', 'A', ['S:shutter_speed_dial:15', 'S:aperture_ring:8']),
    ('m-1000-f8', 'A', ['S:shutter_speed_dial:1000', 'S:aperture_ring:8']),
    ('a-f8', 'A', ['S:aperture_ring:8']),
    ('s-250', 'A', ['S:shutter_speed_dial:250']),
    ('mod-auto', 'G', []),
    # M68 ISO through stock's menu: MENU (shooting 1), down to ISO, OK opens the popup on the current ISO (200), n
    # rows up (toward higher ISO) or down (L, then AUTO), OK, BACK; then a manual 1/125 f/8 shot
    ('iso-up3', 'A', ISO(3, 'up')), ('iso-up9', 'A', ISO(9, 'up')), ('iso-up13', 'A', ISO(13, 'up')),
    ('iso-down1', 'A', ISO(1, 'down')), ('iso-down3', 'A', ISO(3, 'down')),
    ('mod-m-125-f8', 'G', ['S:shutter_speed_dial:125', 'S:aperture_ring:8']),
    # the 1/1000 at f/8 clip (m68-e-m-1000-f8): neighbouring shutter speeds and apertures
    ('m-250-f8', 'A', ['S:shutter_speed_dial:250', 'S:aperture_ring:8']),
    ('m-500-f8', 'A', ['S:shutter_speed_dial:500', 'S:aperture_ring:8']),
    ('m-2000-f8', 'A', ['S:shutter_speed_dial:2000', 'S:aperture_ring:8']),
    ('m-4000-f16', 'A', ['S:shutter_speed_dial:4000', 'S:aperture_ring:16']),
    ('m-1000-f16', 'A', ['S:shutter_speed_dial:1000', 'S:aperture_ring:16']),
    ('m-60-f8', 'A', ['S:shutter_speed_dial:60', 'S:aperture_ring:8']),
]
# A walk of stock's menu tabs (screens only; no setting is changed): MENU, 16 rows down per tab, LEFT to the tab
# column, DOWN to the next tab, RIGHT into it; eleven tabs.
WALK = [OK] + ([D] * 16 + ['P:selector.left::4', D, 'P:selector.right::4']) * 11 + [BACK, BACK]


# M68 Track C/D runs through stock's own controls. SHOOTING MENU 2 (m68-n-menu): row 0 ND FILTER, 1 COLOR,
# 2 SHARPNESS, 3 HIGHLIGHT TONE, 4 SHADOW TONE, 5 NOISE REDUCTION. MENU opens on tab 1's first row; LEFT, DOWN, RIGHT
# enters tab 2 on ND FILTER. Each opens the row's popup, moves n rows, OK, BACK, peeks the stock input fields and
# takes a manual 1/125 f/8 shot (the m68-e-m-125-f8 reference).
FIELDS = ['PEEK:0xca2d34:4', 'PEEK:0xca2d38:4', 'PEEK:0xca2b90:4', 'PEEK:0xca2d3c:4', 'PEEK:0xca2de4:4',
          'PEEK:0xca2e10:4', 'PEEK:0xca2770:4']
M125 = ['S:shutter_speed_dial:125', 'S:aperture_ring:8']


def tab2(row, way, n):
    return ([OK, 'P:selector.left::4', D, 'P:selector.right::4'] + [D] * row + [OK, 'R:50'] +
            [f'P:selector.{way}::4'] * n + ['R:50', OK, 'R:50', BACK, 'R:50'])


CONTROLS = {
    'm68-k-nd-down1': M125 + FIELDS + tab2(0, 'down', 1) + FIELDS,
    'm68-k-nd-up1': M125 + FIELDS + tab2(0, 'up', 1) + FIELDS,
    'm68-k-hl-up2': M125 + tab2(3, 'up', 2) + FIELDS,
    'm68-k-hl-down2': M125 + tab2(3, 'down', 2) + FIELDS,
    'm68-k-sh-up2': M125 + tab2(4, 'up', 2) + FIELDS,
    'm68-k-nr-down2': M125 + tab2(5, 'down', 2) + FIELDS,
    'm68-k-nr-up2': M125 + tab2(5, 'up', 2) + FIELDS,
    # focus ring in M (MF) and AF-S; the screens show the distance scale
    'm68-k-focus-mf': ['S:focus_mode_selector:M', 'R:50'] + FIELDS + ['ROT:focus_ring:20', 'R:50', 'ROT:focus_ring:-40',
                                                                     'R:50'] + FIELDS,
    'm68-k-focus-afs': ['ROT:focus_ring:20', 'R:50'] + FIELDS,
    # VIEW MODE: four presses, the fields after each (eye sensor +0x6e0, live view +0x70c)
    'm68-k-view': FIELDS + ['P:view_mode_button', 'R:30'] + FIELDS + ['P:view_mode_button', 'R:30'] + FIELDS +
                  ['P:view_mode_button', 'R:30'] + FIELDS + ['P:view_mode_button', 'R:30'] + FIELDS,
}


def write_steps(qual):
    qual.mkdir(parents=True, exist_ok=True)
    names = []
    for name, stage, settings in RUNS:
        n = f'm68-e-{name}'
        (qual / f'{n}-steps.txt').write_text(' '.join(['R:100'] + settings + ['R:100'] + SHOT) + '\n')
        (qual / f'{n}-stage.txt').write_text(stage + '\n')
        names.append(n)
    for n, steps in CONTROLS.items():
        (qual / f'{n}-steps.txt').write_text(' '.join(['R:100'] + steps + ['R:100'] + SHOT) + '\n')
        (qual / f'{n}-stage.txt').write_text('A\n')
        names.append(n)
    (qual / 'batch3.txt').write_text('\n'.join(CONTROLS) + '\n')
    (qual / 'm68-n-menu-steps.txt').write_text(' '.join(['R:100'] + WALK) + '\n')
    (qual / 'm68-n-menu-stage.txt').write_text('A\n')
    (qual / 'exposure-runs.txt').write_text('\n'.join(names) + '\n')
    print('\n'.join(names))


def exif(path):
    from PIL import Image
    im = Image.open(path)
    e = im.getexif()
    sub = e.get_ifd(0x8769)

    def num(v):
        try:
            return float(v)
        except (TypeError, ValueError, ZeroDivisionError):
            return None
    return dict(exposure_time=num(sub.get(0x829a)), f_number=num(sub.get(0x829d)), iso=sub.get(0x8827),
                bias=num(sub.get(0x9204)), program=sub.get(0x8822), metering=sub.get(0x9207),
                size=list(im.size))


def luminance(path):
    from PIL import Image
    import numpy as np
    y = np.asarray(Image.open(path).convert('L'), dtype=np.float64)
    return dict(mean=round(float(y.mean()), 3), std=round(float(y.std()), 3), clip_hi=round(float((y >= 254).mean()), 5),
                clip_lo=round(float((y <= 1).mean()), 5), p50=float(np.percentile(y, 50)))


def check(qual, out):
    result = {}
    for name in (qual / 'exposure-runs.txt').read_text().split():
        p = qual / name / 'report.json'
        if not p.exists():
            result[name] = dict(missing=True)
            continue
        r = json.loads(p.read_text())
        jpgs = sorted((qual / name).glob('save*/DSCF*.JPG'))
        res = dict(error=r.get('error'), files=[j.name for j in jpgs])
        if jpgs:
            res.update(exif=exif(jpgs[-1]), luminance=luminance(jpgs[-1]))
        result[name] = res
    Path(out).write_text(json.dumps(result, indent=1))
    for k, v in result.items():
        print(k, v.get('error'), v.get('exif'), v.get('luminance'))


if __name__ == '__main__':
    if sys.argv[1] == 'steps':
        write_steps(Path(sys.argv[2]))
    else:
        check(Path(sys.argv[2]), sys.argv[3])
