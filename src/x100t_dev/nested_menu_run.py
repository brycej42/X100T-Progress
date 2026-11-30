# SPDX-License-Identifier: GPL-2.0-or-later
"""Nested effect menus, driven by native keys: key scripts, damaged cards and the verification batch.

Every run is a real emulated boot. Only `damaged` edits a card image, and only the settings file on it.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import struct
import subprocess
import sys

ENGLISH = Path('reports/film-ui/lang/english3')
OUT = Path('reports/nested-final')
TO_GRAIN_ROW = 'OPEN LEFT DOWN DOWN DOWN DOWN RIGHT DOWN DOWN DOWN DOWN DOWN DOWN'
OK, BACK = 'EXE_M', 'DISP_B'
MAGIC = b'FXS1'
RECORD_BYTES = 44
SECTOR = 512


def group(first, second):
    """From a parent row: both children by OK, then BACK to the row list."""
    return [OK, OK, *['DOWN'] * first, OK, 'DOWN', OK, *['DOWN'] * second, OK, BACK]


def drive(values):
    """Native keys that set all six values on a card with none saved."""
    keys = TO_GRAIN_ROW.split() + group(values[0], values[1]) + ['DOWN'] + group(values[2], values[3])
    keys += ['DOWN', OK, *['DOWN'] * values[4], OK, 'DOWN', OK, *['DOWN'] * values[5], OK, BACK, BACK, BACK]
    return ' '.join(keys)


def canceled():
    """Enter both levels of each group and leave by BACK, changing a choice first."""
    keys = TO_GRAIN_ROW.split() + [OK, OK, 'DOWN', BACK, 'DOWN', OK, 'DOWN', BACK, BACK, 'DOWN', OK, OK, 'DOWN', BACK, BACK]
    return ' '.join(keys + ['DOWN', OK, 'DOWN', BACK, BACK, BACK, BACK])


# Every screen the milestone names, reached by native keys.
SCREENS = (f'{TO_GRAIN_ROW} SHOW {OK} SHOW {OK} SHOW DOWN SHOW {OK} SHOW DOWN {OK} SHOW {BACK} SHOW {BACK} SHOW DOWN SHOW {OK} SHOW {OK} SHOW DOWN DOWN DOWN SHOW {OK} '
           f'DOWN {OK} SHOW DOWN SHOW {OK} {BACK} DOWN SHOW {OK} SHOW DOWN DOWN SHOW {OK} DOWN SHOW {OK} SHOW DOWN DOWN {OK} UP SHOW {BACK} {BACK} {BACK}')


def locate(medium):
    """Sector and offset of the settings record and of its directory entry."""
    geometry = json.loads(medium.geometry())
    found = {}
    total = geometry['data_start'] + geometry['clusters'] * geometry.get('sectors_per_cluster', 64)
    for sector in range(geometry['data_start'], min(total, geometry['data_start'] + 65536)):
        block = bytes(medium.sector(sector))
        if 'record' not in found and block[:4] == MAGIC:
            found['record'] = sector
        at = block.find(b'EFFECTS BIN')
        if at >= 0:
            found['entry'] = sector, at
        if len(found) == 2:
            return found
    raise ValueError('Settings file not found on the card')


def damaged(source, target, kind):
    """A copy of a card whose settings file is damaged one way. The rest of the card is untouched."""
    from .still_effects import CardMedium
    target.mkdir(parents=True, exist_ok=True)
    for name in ('nand.bin', 'packet.txt'):
        (target / name).write_bytes((source / name).read_bytes())
    medium = CardMedium.restored((source / 'card.bin').read_bytes())
    found = locate(medium)
    sector = bytearray(medium.sector(found['record']))
    words = list(struct.unpack_from('<11I', sector))
    if kind == 'magic':
        sector[0] ^= 0xff
    elif kind == 'version':
        struct.pack_into('<I', sector, 4, 2)
    elif kind == 'checksum':
        sector[8] ^= 1
    elif kind == 'garbage':
        sector[:RECORD_BYTES] = bytes(range(0x40, 0x40 + RECORD_BYTES))
    elif kind == 'range':
        words[2] = 9
        total = 0x9e3779b9
        for word in words[:-1]:
            total = (total ^ word) * 16777619 & 0xffffffff
        words[-1] = total
        struct.pack_into('<11I', sector, 0, *words)
    elif kind.startswith('short'):
        entry_sector, at = found['entry']
        entry = bytearray(medium.sector(entry_sector))
        struct.pack_into('<I', entry, at + 28, int(kind[5:]))
        medium.write_sectors(entry_sector, bytes(entry))
    else:
        raise ValueError(kind)
    medium.write_sectors(found['record'], bytes(sector))
    (target / 'card.bin').write_bytes(medium.to_bytes())


def run(name, *arguments):
    output = OUT / name
    if (output / 'run.json').exists():
        return name, 0
    log = open(OUT / f'{name}.log', 'w')
    command = [sys.executable, '-m', 'x100t_dev.launch', '--', '-m', 'x100t_dev.still_effects', '--output', str(output), '--native', *map(str, arguments)]
    return name, subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, env=os.environ).returncode


def batch(jobs, workers):
    with ThreadPoolExecutor(workers) as pool:
        results = list(pool.map(lambda job: run(job[0], *job[1]), jobs))
    for name, code in results:
        print(name, code, flush=True)


GRID = {
    'off': (0, 0, 0, 0, 0, 0), 'g10': (1, 0, 0, 0, 0, 0), 'g20': (2, 0, 0, 0, 0, 0), 'g11': (1, 1, 0, 0, 0, 0), 'g21': (2, 1, 0, 0, 0, 0),
    'h10': (0, 0, 1, 0, 0, 0), 'h20': (0, 0, 2, 0, 0, 0), 'h30': (0, 0, 3, 0, 0, 0), 'h31': (0, 0, 3, 1, 0, 0), 'h32': (0, 0, 3, 2, 0, 0),
    'c1': (0, 0, 0, 0, 1, 0), 'c2': (0, 0, 0, 0, 2, 0), 'b1': (0, 0, 0, 0, 0, 1), 'b2': (0, 0, 0, 0, 0, 2), 'all': (2, 0, 3, 1, 2, 2),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('grid', 'cards'))
    parser.add_argument('--workers', type=int, default=5)
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    media = ('--media', ENGLISH)
    if args.stage == 'grid':
        jobs = [(name, (*media, '--drive', drive(values), *(('--lamps',) if name[0] in 'ha' else ()))) for name, values in GRID.items()]
        jobs.append(('back', (*media, '--drive', canceled())))
        jobs.append(('persist-a', (*media, '--drive', drive((2, 1, 2, 1, 1, 2)), '--save-media', '--halt', '--lamps')))
        jobs.append(('acros-red', (*media, '--film', 20, '--drive', drive((0, 0, 3, 1, 0, 0)), '--save-plane', '--lamps')))
        jobs.append(('acros-warm', (*media, '--film', 20, '--drive', drive((0, 0, 3, 0, 0, 0)), '--save-plane', '--lamps')))
        batch(jobs, args.workers)
        return
    persisted = OUT / 'persist-a'
    jobs = [('locked2', (*media, '--drive', 'LOCK ' + drive((1, 0, 0, 0, 0, 0)))),
            ('film-q2', (*media, '--shots', 0, '--drive', 'OPEN FILMROW EXE_M SHOW DOWN SHOW DOWN SHOW DISP_B DISP_B DISP_B DISP_B K_Q SHOW DISP_B')),
            ('play2', (*media, '--shots', 2, '--between', 'K_PLAY SHOW LEFT SHOW K_PLAY', '--drive', drive((1, 0, 0, 0, 0, 0)))),
            ('screens2', (*media, '--shots', 0, '--drive', SCREENS)),
            ('all2', (*media, '--lamps', '--drive', drive(GRID['all']))),
            ('back2', (*media, '--drive', canceled())),
            ('half2', (*media, '--shots', 0, '--drive', f'{TO_GRAIN_ROW} {OK} {OK} SHOW HALF SHOW OPEN SHOW {OK} SHOW {OK} SHOW {BACK} {BACK} {BACK} {BACK}'))]
    batch(jobs, args.workers)


if __name__ == '__main__':
    main()
