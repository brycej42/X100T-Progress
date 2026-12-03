# SPDX-License-Identifier: GPL-2.0-or-later
"""M48: the optimized clarity (mod/x100t_clarity.c) against M47's sealed implementation (tests/host/clarity_m47_reference.c,
byte-identical to records/m47-end's mod/x100t_clarity.c), compiled for the host with AddressSanitizer and UBSan.
Every output byte must match. Host evidence only: no ARM, no camera."""
import hashlib
import os
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest

DEV = Path(__file__).resolve().parents[1]
BIN = DEV / 'llvm-mingw-20261020-ucrt-x86_64/bin'
WORK = DEV / 'reports/clarity-host'
REFERENCE = DEV / 'tests/host/clarity_m47_reference.c'
M47_SEALED = '1b86c812f9e672a666db4f28548acb895a767ce2c7c2a39ef7e1046805299117'


@pytest.fixture(scope='module')
def host():
    WORK.mkdir(parents=True, exist_ok=True)
    exe = WORK / 'clarity_host.exe'
    compiler = [str(BIN / 'x86_64-w64-mingw32-clang.exe'), '-std=gnu11', '-O1', '-fsanitize=address,undefined',
                '-fno-sanitize-recover=undefined', f'-I{DEV / "mod"}']
    reference = WORK / 'reference.o'
    done = subprocess.run(compiler + ['-Dx100t_clarity_apply=clarity_m47_reference', '-c', str(REFERENCE), '-o', str(reference)],
                          capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-3000:]
    done = subprocess.run(compiler + [str(DEV / 'tests/host/clarity_host.c'), str(DEV / 'mod/x100t_clarity.c'), str(reference),
                                      '-o', str(exe)], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-3000:]
    for runtime in list(BIN.glob('libclang_rt.asan*.dll')) + list(BIN.glob('libunwind.dll')):
        shutil.copy2(runtime, WORK)
    return exe


def run(host, plane, width, height, stride, amount):
    source, out_reference, out_current = (WORK / f'{n}-{width}x{height}-{amount}.bin' for n in ('in', 'reference', 'current'))
    source.write_bytes(plane)
    done = subprocess.run([str(host), str(source), str(out_reference), str(out_current), str(width), str(height), str(stride),
                           str(amount)], capture_output=True, text=True, timeout=300)
    assert done.returncode == 0, done.stderr[-2000:]
    results = done.stdout.split()
    reference, current = out_reference.read_bytes(), out_current.read_bytes()
    for path in (source, out_reference, out_current):
        path.unlink()
    return results, reference, current


def structured(width, height, stride, seed):
    """Random cell-scale structure, gradients, edges and pixel noise, with padding bytes that must survive."""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:height, 0:width]
    luma = 128 + 60 * np.sin(xx / 37.0 + seed) * np.cos(yy / 53.0) + rng.normal(0, 12, (height, width))
    luma[(xx // 97 + yy // 61) % 5 == 0] = 250
    luma[(xx // 41 + yy // 29) % 7 == 0] = 3
    luma = np.clip(np.round(luma), 0, 255).astype(np.uint8)
    rows = rng.integers(0, 256, (height, stride), dtype=np.uint8)          # padding included
    packed = rows[:, :width * 2].reshape(height, width // 2, 4)
    packed[:, :, 0], packed[:, :, 1] = luma[:, 0::2], luma[:, 1::2]
    return rows.tobytes()


def test_reference_is_the_sealed_m47_file():
    assert hashlib.sha256(REFERENCE.read_bytes()).hexdigest() == M47_SEALED


@pytest.mark.parametrize('amount', range(-5, 6))
def test_chart_matches_m47_for_every_amount(host, amount):
    import sys
    sys.path.insert(0, str(DEV / 'src'))
    from x100t_dev import test_chart
    stride, height = 9888, test_chart.HEIGHT
    plane = test_chart.pack(bytes(stride * height), stride)
    results, reference, current = run(host, plane, test_chart.WIDTH, height, stride, amount)
    assert results == ['0', '0'] if amount == 0 else results == ['1', '1']
    assert reference == current
    assert (reference == plane) == (amount == 0)


@pytest.mark.parametrize('width, height, stride', [(4896, 3264, 9888), (1000, 700, 2016), (34, 17, 72), (18, 18, 40),
                                                   (2, 2, 4), (6, 40, 12), (16, 16, 32), (30, 3, 64)])
@pytest.mark.parametrize('amount', [-5, -2, 1, 5])
def test_structured_planes_match_m47(host, width, height, stride, amount):
    plane = structured(width, height, stride, seed=width * 7 + height + amount)
    results, reference, current = run(host, plane, width, height, stride, amount)
    assert results == ['1', '1'] and reference == current
