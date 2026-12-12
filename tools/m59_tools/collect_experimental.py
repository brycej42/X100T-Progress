# SPDX-License-Identifier: GPL-2.0-or-later
"""M59: copy the experimental emulator's evidence into reports/m59-prov/experimental (read only at the source).

The experimental environment lives outside the workspace (<HOME>/Documents/Fuji-X100T/m59-experimental) and is
opt-in only. This copies its small text evidence (environment script, adapters, blocker record, qualification reports,
build and setup logs, upstream statistics) and writes identity.json: the pinned revisions, downloads, toolchain and the
SHA-256 of every experimental binary. Binaries, toolchains and the upstream source are hashed, not copied.
Usage: python reports/m59_tools/collect_experimental.py"""
import hashlib
import json
import shutil
import subprocess
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
X = Path('<HOME>/Documents/Fuji-X100T/m59-experimental')
OUT = DEV / 'reports/m59-prov/experimental'
TEXT = ('exp_env.sh', 'build-attempt7.sh', 'upstream-stat.txt', 'clone.log', 'submodule.log', 'rustup.log', 'py.log',
        'pip.log', 'pip2.log', 'fetch.log', 'jpeg-build.log', 'build.log', 'build-attempt1-int128.log',
        'build-attempt2-pkgconfig.log', 'build-attempt3-symlink-clang.log', 'build-attempt4-ld-lld.log',
        'build-attempt5-libjpeg.log', 'build-attempt7-observation.log', 'build-attempt8-device-inputs.log',
        'build-attempt9-positions.log', 'adapters-unicorn-symlink.patch', 'adapters-x100t-observation.patch',
        'adapters-x100t-device-inputs.patch', 'adapters-x100t-device-inputs-and-positions.patch',
        'tools/src/pkg-config.c')
QUAL = ('BLOCKER.md', 'boot.py', 'boot2.py', 'factory_boot.py', 'q1-boot.log', 'q2-factory.log',
        'x100t-unconfigured-nodes.txt')


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def git(*args):
    return subprocess.run(['git', '--no-optional-locks', '-C', str(X / 'src'), *args], capture_output=True, text=True,
                          check=True, env={**__import__('os').environ, 'GIT_NO_LAZY_FETCH': '1'}).stdout.strip()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name in TEXT:
        target = OUT / name.replace('/', '_')
        shutil.copyfile(X / name, target)
    for run in sorted((X / 'qual').glob('q*')):
        if run.is_dir() and (run / 'report.json').exists():
            shutil.copyfile(run / 'report.json', OUT / f'qual_{run.name}_report.json')
    for name in QUAL:
        shutil.copyfile(X / 'qual' / name, OUT / f'qual_{name}')
    binaries = {}
    for p in (X / 'pkg/fujimod/_native.pyd', X / 'pkg-obs/fujimod/_native.pyd', X / 'target/release/_native.dll'):
        binaries[p.relative_to(X).as_posix()] = dict(sha256=sha(p), bytes=p.stat().st_size)
    downloads = {p.name: dict(sha256=sha(p), bytes=p.stat().st_size) for p in sorted((X / 'dl').iterdir())}
    identity = dict(
        location=X.as_posix(),
        opt_in='source exp_env.sh from m59-experimental; sets X100T_EXPERIMENTAL_EMULATOR=1; never the default',
        upstream=dict(origin=git('remote', 'get-url', 'origin'), head=git('rev-parse', 'HEAD'),
                      date=git('log', '-1', '--format=%cI'), license='GPL-2.0 (LICENSE at the pinned revision)',
                      unicorn_submodule=git('rev-parse', 'HEAD:crates/emulator-cpu-unicorn/vendor/unicorn'),
                      tree_status=git('status', '--short')),
        toolchain=dict(rust='nightly-2026-10-10: rustc 1.101.0-nightly (32dba69d6 2026-10-09), host x86_64-pc-windows-gnullvm',
                       c='llvm-mingw 20261020 ucrt x86_64 (clang 23.1.4)', python='3.14.8 (uv 0.13.1)',
                       python_packages='maturin 1.16.0, cmake 4.5.1, ninja 1.13.2, numpy 2.5.5, pillow 13.0.0, pytest 9.2.0, '
                                       'jsonschema 4.26.0, zstandard 0.26.0, capstone 5.0.9',
                       libjpeg='libjpeg-turbo 3.2.1, static, no SIMD'),
        build='cargo build --locked --release --manifest-path bindings/python/module/Cargo.toml --lib '
              '--no-default-features --features emulator',
        downloads=downloads,
        binaries=binaries,
        binary_roles={'pkg/fujimod/_native.pyd': 'build 6: upstream source plus the Unicorn copy adapter only',
                      'pkg-obs/fujimod/_native.pyd': 'build 9: plus the three X100T catalog adapters (refused at plan)',
                      'target/release/_native.dll': 'the last build output (same bytes as pkg-obs)'},
        copied={n: sha(OUT / n) for n in sorted(p.name for p in OUT.iterdir() if p.name != 'identity.json')},
    )
    (OUT / 'identity.json').write_text(json.dumps(identity, indent=1) + '\n')
    print(json.dumps({k: identity[k] for k in ('upstream', 'binaries')}, indent=1))


if __name__ == '__main__':
    main()
