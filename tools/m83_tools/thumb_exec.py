# SPDX-License-Identifier: GPL-2.0-or-later
"""M83 Thumb-execution evidence (X100T_M83_THUMB2_QUALIFICATION.md): which instruction set actually executed the mod's
recipe, directory and library code in a native run.

Two approved-runner runs replay m83-b26-list (M79's card, RECIPES opened, both rows listed) with still_effects'
read-only RAM write watch from the first instruction (--watch-ranges) on the mod state the directory scan and the recipe
library write: x100t_fx_directory (STATE + 0x2200, 0x100 B) and x100t_fx_recipes through x100t_fx_library (STATE +
0x2400 to 0x2640). The card scan and library load run at boot, so the watch starts before the mod is installed. One run
uses the all-ARM image, the other the image with X100T_THUMB. Every write is recorded with its PC; nothing feeds back.

Each recorded PC inside the image is mapped to the FUNC symbol that contains it in that image's own ELF (symbol bit 0
set: a Thumb function) and its instruction is disassembled in that state. A PC equal to 2 mod 4 can only be fetched in
Thumb state.

The first pair (m83-probe-thumbexec-*) started its watch with a drive token, after boot, and recorded nothing; it is kept
in m59-experimental/m83/attempts/thumbexec-drive-watch.

    python reports/m83_tools/thumb_exec.py symbols     builds both images; keeps symbol tables and ELF paths
    python reports/m83_tools/thumb_exec.py run         the two runs (m83-probe-thumbexec2-{arm,thumb})
    python reports/m83_tools/thumb_exec.py analyse     writes reports/m83-prov/thumb/exec/analysis.json"""
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m83_tools import DEV, PROV  # noqa: E402  (installs the write guard)
from m83_tools.probe import launch, recorded  # noqa: E402
from m82_tools.thumb_qual import argv  # noqa: E402

OUT = PROV / 'thumb/exec'
LLVM = DEV / 'llvm-mingw-20261020-ucrt-x86_64/bin'
THUMB_FILES = 'x100t_fx_profiles.c x100t_fx_directory.c x100t_fx_settings.c x100t_fx_recipes.c'
CONFIGS = {'arm': {}, 'thumb': {'X100T_THUMB': THUMB_FILES}}
STATE = 0x5F0000
IMAGE = (0x5A0000, 0x5F0000)
SPANS = ((STATE + 0x2200, STATE + 0x2300), (STATE + 0x2400, STATE + 0x2640))
SOURCE = 'm83-b26-list'
RUN = 'm83-probe-thumbexec2'
CLEAN = ('X100T_PLAYBACK', 'X100T_RAF_GEOMETRY', 'X100T_SMOOTH_SKIN_LEVEL', 'X100T_FX_DEFINES', 'X100T_THUMB')


def work(config):
    return DEV / 'reports/grain-arm/build' / f'm83-thumbexec-{config}'


def symbols():
    OUT.mkdir(parents=True, exist_ok=True)
    result = {}
    for config, extra in CONFIGS.items():
        env = {k: v for k, v in os.environ.items() if k not in CLEAN}
        env.update(extra, X100T_FX_WORK=f'm83-thumbexec-{config}')
        code = ('import sys; sys.path.insert(0, "src"); from x100t_dev import still_effects as S; '
                'c, s = S.build(); print(len(c), int(bool(S.THUMB)))')
        line = subprocess.run([sys.executable, '-c', code], cwd=DEV, env=env, check=True, capture_output=True,
                              text=True).stdout.split()
        elf = work(config) / 'fx.elf'
        table = subprocess.run([str(LLVM / 'llvm-readelf.exe'), '--symbols', '--wide', str(elf)], check=True,
                               capture_output=True, text=True).stdout
        (OUT / f'{config}-symbols.txt').write_text(table)
        image = (work(config) / 'fx.bin').read_bytes()
        result[config] = dict(image_bytes=len(image), sha256=hashlib.sha256(image).hexdigest(), thumb=line[1] == '1',
                              elf=elf.relative_to(DEV).as_posix(), symbols=f'{config}-symbols.txt')
        print(config, result[config], flush=True)
    (OUT / 'images.json').write_text(json.dumps(result, indent=1) + '\n')


def run():
    arguments = recorded(SOURCE)
    drive = json.loads((DEV / 'reports/custom-run' / SOURCE / 'run.json').read_text())['arguments']['drive']
    ranges = OUT / 'watch-ranges.json'
    ranges.write_text(json.dumps([[hex(a), hex(b)] for a, b in SPANS]) + '\n')
    flags = argv(arguments) + ['--drive', drive, '--watch-ranges', str(ranges)]
    for config, extra in CONFIGS.items():
        print(config, launch(f'{RUN}-{config}', flags, extra), flush=True)


def functions(config):
    out = []
    for line in (OUT / f'{config}-symbols.txt').read_text().splitlines():
        f = line.split()
        if len(f) >= 8 and f[3] == 'FUNC':
            value, size = int(f[1], 16), int(f[2], 0)
            out.append((value & ~1, size, bool(value & 1), f[7]))
    return sorted(out)


def containing(table, pc):
    for start, size, thumb, name in table:
        if start <= pc < start + max(size, 1):
            return start, thumb, name
    return None


def disassemble(config, pc, thumb):
    triple = 'thumbv7r-none-eabi' if thumb else 'armv7r-none-eabi'
    text = subprocess.run([str(LLVM / 'llvm-objdump.exe'), '-d', f'--triple={triple}', f'--start-address={pc:#x}',
                           f'--stop-address={pc + 4:#x}', str(DEV / json.loads((OUT / 'images.json').read_text())[config]['elf'])],
                          check=True, capture_output=True, text=True).stdout
    rows = [line.strip() for line in text.splitlines() if line.strip().startswith(f'{pc:x}:')]
    return rows[0] if rows else None


def analyse():
    images = json.loads((OUT / 'images.json').read_text())
    result = dict(source=SOURCE, spans=[[hex(a), hex(b)] for a, b in SPANS], images=images, runs={})
    for config in CONFIGS:
        name = f'{RUN}-{config}'
        report = json.loads((DEV / 'reports/custom-run' / name / 'run.json').read_text())
        table = functions(config)
        watch = report['watch']
        rows, summary = [], dict(records=watch['records'], violation=watch['violation'], write_keys=len(watch['writes']),
                                 image_pcs=0, thumb_pcs=0, arm_pcs=0, pc_mod4_2=0, outside_image=0, no_pc=0,
                                 unmapped=0, thumb_bytes=0, arm_bytes=0)
        for key, size in watch['writes'].items():
            source, page, pc_field = key.split(' ')
            pc_text = pc_field[3:]
            if pc_text == 'None':
                summary['no_pc'] += 1
                rows.append(dict(key=key, bytes=size, function=None))
                continue
            pc = int(pc_text, 16)
            if not IMAGE[0] <= pc < IMAGE[1]:
                summary['outside_image'] += 1
                rows.append(dict(key=key, bytes=size, pc=hex(pc), function=None))
                continue
            summary['image_pcs'] += 1
            hit = containing(table, pc)
            if hit is None:
                summary['unmapped'] += 1
                rows.append(dict(key=key, bytes=size, pc=hex(pc), function=None))
                continue
            start, thumb, function = hit
            summary['thumb_pcs' if thumb else 'arm_pcs'] += 1
            summary['thumb_bytes' if thumb else 'arm_bytes'] += size
            summary['pc_mod4_2'] += pc % 4 == 2
            rows.append(dict(key=key, bytes=size, pc=hex(pc), function=function, offset=pc - start, thumb=thumb,
                             instruction=disassemble(config, pc, thumb)))
        result['runs'][config] = dict(run=name, failure=report.get('failure'), code_bytes=report.get('code_bytes'),
                                      summary=summary, writes=sorted(rows, key=lambda r: r.get('pc') or ''))
        print(config, report.get('code_bytes'), report.get('failure'), summary, flush=True)
    (OUT / 'analysis.json').write_text(json.dumps(result, indent=1) + '\n')


if __name__ == '__main__':
    dict(symbols=symbols, run=run, analyse=analyse)[sys.argv[1]]()
