# SPDX-License-Identifier: GPL-2.0-or-later
"""M41: close-of-milestone integrity check. Verifies the firmware, the approved emulator, both FujiMod trees (the M35
tree hash: relative path, NUL, SHA-256 digest per file; target, __pycache__, .git and node_modules excluded) and
Jake's checkout (read-only git, no optional locks). Writes reports/m41-prov/final/integrity.json; fails on any
difference. Offline; no camera.

Usage: python reports/m41_tools/integrity_check.py"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
OUT = DEV / 'reports/m41-prov/final/integrity.json'
FIRMWARE = DEV.parents[1] / 'firmware/x100t/1.11/original/FPUPDATE.DAT'
FIRMWARE_SHA = '8c84b29e3b9b4b7385653e66c7027707995826ddf29a7e80232302de60f3dd3d'
JAKE = Path(r'<PRIVATE_CHECKOUT>')
JAKE_HEAD = '<private rev>'
TREES = {'fork/fujimod': (2860, '6bd932b9e9624c3a76ab93859c8a6d518dda43e0e11ec5986440ac40d3957a7f'),
         '../../fujimod': (3235, 'e9f89e2f78aad5ea4f0dfd76d00f39146e191e7f49f626233988a5a0fee8041d')}
SKIP = {'target', '__pycache__', '.git', 'node_modules'}


def tree(root):
    h, n = hashlib.sha256(), 0
    for p in sorted(x for x in root.rglob('*') if x.is_file() and not SKIP & set(x.parts)):
        h.update(p.relative_to(root).as_posix().encode() + b'\0')
        h.update(hashlib.sha256(p.read_bytes()).digest())
        n += 1
    return n, h.hexdigest()


def git(*args):
    return subprocess.run(['git', '--no-optional-locks', '-C', str(JAKE), *args], capture_output=True, text=True,
                          check=True).stdout


def main():
    sys.path.insert(0, str(DEV / 'src'))
    from x100t_dev import emulator_identity
    status = git('status', '--porcelain').splitlines()
    result = dict(
        firmware=dict(size=FIRMWARE.stat().st_size, sha256=hashlib.sha256(FIRMWARE.read_bytes()).hexdigest()),
        emulator=emulator_identity.select(),
        trees={k: list(tree(DEV / k)) for k in TREES},
        jake=dict(head=git('rev-parse', 'HEAD').strip(), modified=sum(1 for l in status if not l.startswith('??')),
                  untracked=sum(1 for l in status if l.startswith('??'))))
    checks = dict(firmware=result['firmware'] == dict(size=53086984, sha256=FIRMWARE_SHA),
                  emulator=result['emulator']['sha256'] == emulator_identity.APPROVED_SHA256,
                  trees={k: tuple(v) == TREES[k] for k, v in result['trees'].items()},
                  jake=result['jake']['head'].startswith(JAKE_HEAD) and result['jake']['modified'] == 20
                  and result['jake']['untracked'] == 0)
    result['checks'] = checks
    ok = checks['firmware'] and checks['emulator'] and all(checks['trees'].values()) and checks['jake']
    result['ok'] = ok
    OUT.write_text(json.dumps(result, indent=1, default=str))
    print(json.dumps(checks), 'OK' if ok else 'FAILED')
    if not ok:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
