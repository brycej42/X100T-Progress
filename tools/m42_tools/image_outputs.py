# SPDX-License-Identifier: GPL-2.0-or-later
"""M42: which recorded emulator settings change the captured image. Reads every reports/custom-run/*/run.json that
has a captured JPEG, groups the runs by everything that is not a film or effect argument (media, drive, recipe card,
shots, seed and so on), and within each group compares each run's first JPEG with the group's reference run
(film 0 = PROVIA, effects off). Per run: the file and decoded-pixel SHA-256, dimensions, mode, EXIF color space and
Fujifilm FilmMode (MakerNote tag 0x1401), the pre-encode plane hash recorded by the run, and the decoded mean
absolute difference against the reference. Repeatability: runs with identical arguments are compared with each
other. Read only; nothing is emulated. Writes reports/m42-prov/image_outputs.json.

Usage: python reports/m42_tools/image_outputs.py"""
import collections
import hashlib
import io
import json
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
RUNS = DEV / 'reports/custom-run'
OUT = DEV / 'reports/m42-prov/image_outputs.json'
VARIED = ('film', 'after', 'effect', 'strength', 'size', 'blue', 'order', 'halo', 'halo_color', 'texture', 'raise_percent')
IGNORED = ('output', 'save_plane', 'save_media', 'watch_bank', 'watch_pass', 'words', 'halt')


def fuji_film_mode(jpeg):
    """FilmMode (0x1401) from the FUJIFILM MakerNote, or None. The MakerNote is located through EXIF tag 0x927c."""
    image = Image.open(io.BytesIO(jpeg))
    exif = image.getexif()
    ifd = exif.get_ifd(0x8769)
    note = ifd.get(0x927c)
    color_space = ifd.get(0xa001)
    if not isinstance(note, (bytes, bytearray)) or not note.startswith(b'FUJIFILM'):
        return color_space, None
    offset = struct.unpack('<I', note[8:12])[0]
    count = struct.unpack('<H', note[offset:offset + 2])[0]
    for k in range(count):
        tag, kind, n, value = struct.unpack('<HHII', note[offset + 2 + 12 * k: offset + 14 + 12 * k])
        if tag == 0x1401:
            return color_space, value & 0xffff
    return color_space, None


def describe(run):
    d = run.parent
    jpgs = sorted(d.glob('*.JPG'))
    data = jpgs[0].read_bytes()
    image = Image.open(io.BytesIO(data))
    pixels = np.asarray(image.convert('RGB'))
    color_space, film_mode = fuji_film_mode(data)
    j = json.loads(run.read_text())
    arguments = j.get('arguments') or {}
    shots = j.get('shots') or []
    return dict(run=d.name, jpeg=jpgs[0].name, file_sha256=hashlib.sha256(data).hexdigest(),
                pixel_sha256=hashlib.sha256(pixels.tobytes()).hexdigest(), size=list(image.size), mode=image.mode,
                exif_color_space=color_space, film_mode=film_mode,
                plane=shots[0].get('plane') if shots else None,
                effect_state={k: (shots[0].get('state') or {}).get(k) for k in ('effect', 'strength', 'blue', 'size', 'chrome_pairs', 'runs')} if shots else None, fsim=(shots[0].get('modes') or {}).get('fsim') if shots else None,
                varied={k: arguments.get(k) for k in VARIED if k in arguments},
                fixed=json.dumps({k: v for k, v in sorted(arguments.items()) if k not in VARIED + IGNORED}, sort_keys=True)), pixels


def is_reference(varied):
    return varied.get('film') in ('0', 'None', None) and varied.get('effect') in ('0', None) and varied.get('strength') in ('off', None) \
        and varied.get('halo') in ('0', None) and varied.get('texture') in ('0', None) and varied.get('raise_percent') in ('0', None)


def main():
    groups = collections.defaultdict(list)
    for run in sorted(RUNS.glob('*/run.json')):
        if not any(run.parent.glob('*.JPG')):
            continue
        try:
            row, pixels = describe(run)
        except Exception as error:  # an unreadable capture is reported, not skipped silently
            groups['unreadable'].append((dict(run=run.parent.name, error=repr(error)), None))
            continue
        groups[row['fixed']].append((row, pixels))
    report = []
    for fixed, members in groups.items():
        if fixed == 'unreadable':
            report.append(dict(group='unreadable', runs=[m[0] for m in members]))
            continue
        refs = [m for m in members if is_reference(m[0]['varied'])]
        reference = refs[0] if refs else None
        rows = []
        for row, pixels in members:
            if reference is not None and pixels.shape == reference[1].shape:
                row['mean_abs_diff_vs_reference'] = round(float(np.abs(pixels.astype(np.int16) - reference[1].astype(np.int16)).mean()), 3)
                row['pixels_equal_reference'] = row['pixel_sha256'] == reference[0]['pixel_sha256']
            rows.append(row)
        same = collections.defaultdict(list)
        for row in rows:
            same[json.dumps(row['varied'], sort_keys=True)].append(row)
        repeats = [dict(varied=k, runs=[r['run'] for r in v], identical_pixels=len({r['pixel_sha256'] for r in v}) == 1)
                   for k, v in same.items() if len(v) > 1]
        for row in rows:
            row.pop('fixed')
        report.append(dict(group=json.loads(fixed), reference=reference[0]['run'] if reference else None, runs=rows, repeats=repeats))
    OUT.write_text(json.dumps(report, indent=1))
    print(len(report), 'groups', sum(len(g['runs']) for g in report), 'runs')


if __name__ == '__main__':
    main()
