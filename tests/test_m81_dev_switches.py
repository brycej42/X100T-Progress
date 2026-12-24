# SPDX-License-Identifier: GPL-2.0-or-later
"""M81 development switches (X100T_M81_SMOOTH_SKIN.md, X100T_M81_PIPELINE_MEMORY.md, X100T_M81_POWER_STATE_BINDING.md):
SMOOTH SKIN and the pipeline-memory instrumentation are compiled only on request and the default build carries
neither; the adapted engine is upstream's bytes; the experimental runner's power check answers the session's state and
leaves builds without it alone. Static and host checks only."""
import hashlib
import importlib.util
import os
import subprocess
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[1]
SKIN = DEV / 'adapted/upstream-m81/smooth-skin'
UPSTREAM = {   # the private upstream repository d41ebb72 (a private upstream change, Christopher Rudmin), git show of decomp/mods/lib/smooth-skin/...
    'smooth_skin.c': '6aed4ce9160790abdb8ac813e8b3bfd715f60922b2d3a7b6bb63d02c37bbafc1',
    'smooth_skin_row.S': '560416f5ee72d44c264c6a3c522f12acae02f239d2774748c2f78ac3de260e9c',
    'include/x70_smooth_skin.h': '4ab95301e9d68be1e0baca6405fef757ab39cf3f378cb8a6001eff9143bee359',
    'tests/smooth_skin_model.py': 'bafdc90ee19926752bbbe5a3226ddd1b9a17811c67d1bc531ff07bdbd515deca',
}


def test_smooth_skin_engine_is_upstreams_bytes():
    for name, digest in UPSTREAM.items():
        assert hashlib.sha256((SKIN / name).read_bytes()).hexdigest() == digest, name


def test_default_build_has_no_smooth_skin_or_instrumentation():     # M82: name kept; see the M82 correction below
    code = ('import os, sys; [os.environ.pop(k, None) for k in ("X100T_SMOOTH_SKIN_LEVEL", "X100T_FX_DEFINES")]; '
            'from x100t_dev import still_effects as s; print(repr(s.SMOOTH_SKIN_LEVEL))')
    env = {k: v for k, v in os.environ.items() if k not in ('X100T_SMOOTH_SKIN_LEVEL', 'X100T_FX_DEFINES')}
    out = subprocess.run([sys.executable, '-c', code], capture_output=True, text=True, env=env, cwd=DEV, timeout=120)
    assert out.stdout.strip().splitlines()[-1] == "''", out.stderr
    source = (DEV / 'mod/x100t_still_effects.c').read_bytes().decode()
    # both additions sit behind their defines; without them the pass is the M80 pass
    # M82 correction (2026-12-16, X100T_M82_SMOOTH_SKIN.md): SMOOTH SKIN is now a native setting (value 23), so the
    # default build links the engine and the pass reads the setting, OFF by default (M57 load test: values[23] == 0).
    # X100T_SMOOTH_SKIN_LEVEL stays a development-only override behind its define, the instrumentation stays behind its
    # define, and a RAW CONVERSION pass never smooths (status 6). The M81 property is replaced, not dropped: the
    # default build still smooths nothing unless the setting is chosen.
    assert '#ifdef X100T_SMOOTH_SKIN_LEVEL\r\n    return X100T_SMOOTH_SKIN_LEVEL;\r\n#else\r\n    return x100t_fx_values[FX_SMOOTH_SKIN];' in source
    assert '#define smooth_skin(view, pitch, request, width, height) ((void)0)' not in source
    assert 'x100t_fx_skin[0] = 6;' in source and '(skin_level() && !converting)' in source
    assert '#ifdef X100T_PIPELINE_MEMORY' in source and '#define PIPELINE(stage) ((void)0)' in source
    memory = (DEV / 'mod/x100t_fx_memory.c').read_bytes().decode()
    assert memory.count('#ifdef X100T_PIPELINE_MEMORY') == 2


def _runner():
    spec = importlib.util.spec_from_file_location('m81_run', DEV / 'experimental/m63_loader/run.py')
    module = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(DEV / 'experimental/m63_loader'))
    try:
        spec.loader.exec_module(module)
    finally:
        sys.path.remove(str(DEV / 'experimental/m63_loader'))
    return module


class _Session:
    def __init__(self, off):
        self.off = off

    def powered_off(self):
        return self.off


class _Board:
    def __init__(self, session):
        self.session = session


def test_runner_power_check_follows_the_session():
    run = _runner()
    assert run.powered_off(_Board(_Session(True))) is True
    assert run.powered_off(_Board(_Session(False))) is False
    assert run.powered_off(_Board(object())) is False        # builds 4-9: no method, M80 behavior
