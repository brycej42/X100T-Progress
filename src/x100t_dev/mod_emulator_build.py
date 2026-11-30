# SPDX-License-Identifier: GPL-2.0-or-later
"""Build a mod for emulated RAM only, using Jake's mod.py unchanged.

Local differences, all recorded in the result:
- Python reads of the target, facts and lib.json are redirected to local copies.
- clang and ld.lld replace the pinned GCC 4.6.4, so code bytes differ from a
  reference build.
- Changed stock unit binaries are never written: the patched image exists only
  in emulated memory.
"""
import argparse
import json
import os
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
DEV = ROOT / '.tools/x100t-dev'
OVERLAY = DEV / 'overlay'
CANDIDATE = DEV / 'reports/mod-target-candidate/x100t-111.candidate.json'
FACTS = ROOT / 'firmware/x100t/1.11/facts.json'
LLVM = DEV / 'llvm-mingw-20261020-ucrt-x86_64/bin'
CLANG = ['--target=armv7a-none-eabi', '-ffreestanding', '-fno-pic', '-mno-unaligned-access',
         '-Wno-everything', '-fno-integrated-cc1']
# Located by bytes and caller shape; see X100T_MOD_BUILD.md.
FILM_SYMBOLS = {
    'ui_film_compatibility_keys': (0xa750d4, 0xa6bfa0, 'data'),
    'ui_film_compatibility_rules': (0xa752a8, 0xa6c18c, 'data'),
    'ui_film_conversion_slot': (0xb58bcc, 0xb55be8, 'data'),
    'ui_film_bracket_0_conversion_slot': (0xb58bd4, 0xb55bf4, 'data'),
    'ui_film_bracket_1_conversion_slot': (0xb58bd8, 0xb55bf8, 'data'),
    'ui_film_bracket_2_conversion_slot': (0xb58bdc, 0xb55bfc, 'data'),
    'ui_input_set_fsim': (0x9031fc, 0x8fe3f4, 'function'),
}
# X70 has six bracket slots and one indexed setter; X100T has three and three setters.
DROPPED = {'ui_film_bracket_3_conversion_slot', 'ui_film_bracket_4_conversion_slot',
           'ui_film_bracket_5_conversion_slot', 'ui_input_set_film_simulation_bracket'}
SH = Path(os.environ.get('X100T_SH', 'C:/Program Files/Git/bin/sh.exe'))


def overlay():
    """Write local copies and name them in the read redirect; tracked files stay untouched."""
    OVERLAY.mkdir(parents=True, exist_ok=True)
    candidate = json.loads(CANDIDATE.read_text())
    facts = json.loads(FACTS.read_text())
    symbols = facts['facts']['mod_symbols']['value']['symbols']
    changed = {}
    for name, address in candidate['symbol_overrides'].items():
        changed[name] = dict(old=hex(symbols[name]['address']), new=address)
        symbols[name]['address'] = int(address, 0)
    for name, (address, reference, kind) in FILM_SYMBOLS.items():
        symbols[name] = dict(address=address, unit='main', reference_address=reference, kind=kind,
                             grade='identical' if kind == 'function' else 'literal-identical')
    bundle = facts['facts']['mod_symbols']['value']
    for key, value in bundle.items():
        if isinstance(value, dict) and key != 'symbols':
            for name in FILM_SYMBOLS:
                value.pop(name, None)
    library = ROOT / 'decomp/mods/lib/films/lib.json'
    meta = json.loads(library.read_text())
    meta['symbols'] = [name for name in meta['symbols'] if name not in DROPPED]
    target = ROOT / 'decomp/mods/targets/x100t-111.json'
    files = {FACTS: facts, library: meta, target: candidate}
    table = {}
    for path, document in files.items():
        local = OVERLAY / path.name.replace('.json', '.local.json')
        local.write_text(json.dumps(document, indent=1))
        table[str(path)] = str(local)
    redirect = OVERLAY / 'redirect.json'
    redirect.write_text(json.dumps(table, indent=1))
    os.environ['X100T_REDIRECT'] = str(redirect)
    return changed


def patched_generator():
    """film generator with X100T table shapes; written next to the other local inputs."""
    text = (ROOT / 'decomp/mods/lib/films/generate.py').read_text(encoding='utf-8')
    import importlib.util
    spec = importlib.util.spec_from_file_location('edits', DEV / 'src/x100t_dev/film_generator_edits.py')
    edits = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(edits)
    for old, new in edits.EDITS:
        if old not in text:
            raise ValueError('Generator edit no longer applies: ' + old[:50])
        text = text.replace(old, new)
    path = OVERLAY / 'generate.x100t.py'
    path.write_text(text, encoding='utf-8')
    return path


class Process:
    """subprocess with clang in place of ccache and the GCC driver."""
    def __getattr__(self, name):
        return getattr(subprocess, name)

    def run(self, argv, **options):
        options.pop('pass_fds', None)
        if isinstance(argv, list) and argv[0] == 'ccache':
            argv = [str(LLVM / 'clang.exe'), *CLANG, *argv[2:]]
        if isinstance(argv, list):
            for index, item in enumerate(argv):
                if Path(str(item)).name == 'generate.py' and Path(str(item)).parent.name == 'films':
                    argv = [*argv[:index], str(DEV / 'src/x100t_dev/run_patched.py'),
                            str(patched_generator()), str(item), *argv[index + 1:]]
                    break
        return subprocess.run(argv, **options)


def copy_link(self, target, target_is_directory=False):
    """Windows refuses unprivileged symlinks; a copy never exposes tracked files to temp cleanup."""
    source = Path(target)
    if not source.is_absolute():
        source = self.parent / source
    if source.is_dir():
        shutil.copytree(source, self, ignore=lambda d, names: [
            n for n in names if n.endswith(('.c', '.o', '.S', '.s')) and not (Path(d) / n).is_dir()])
    else:
        shutil.copy2(source, self)


def prepare(build, mod):
    Path.symlink_to = copy_link
    build.CC = (LLVM / 'clang.exe').as_posix()
    build.LD = (DEV / 'arm-bin/arm-ld').as_posix()
    build.OBJCOPY = (DEV / 'arm-bin/arm-objcopy').as_posix()
    build.require_toolchain = lambda: None

    def in_toolchain(commands, stdin=b'', check=True, cwd=None):
        script = 'set -e\n' + '\n'.join(commands)
        done = subprocess.run([str(SH), '-c', script], input=stdin, capture_output=True, cwd=cwd)
        if not check:
            return done.returncode == 0, done.stdout, done.stderr.decode(errors='replace')
        sys.stderr.write(done.stderr.decode(errors='replace'))
        if done.returncode:
            raise RuntimeError('toolchain command failed')
        return done.stdout
    build.in_toolchain = in_toolchain
    mod.subprocess = Process()
    import modassets
    modassets.subprocess = Process()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', default=str(DEV / 'reports/mod-emu/film-sims'))
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if not os.environ.get('X100T_REDIRECT_ACTIVE'):
        overlay()
        os.environ['X100T_REDIRECT_ACTIVE'] = '1'
        sys.exit(subprocess.run([sys.executable, __file__, *sys.argv[1:]]).returncode)
    changed = {}
    sys.path.insert(0, str(ROOT / 'decomp/tools'))
    sys.argv = ['mod.py']
    os.environ.setdefault('X70_BUILD_ROOT', str(DEV / 'reports/mod-emu/build-root'))
    import build
    import mod
    prepare(build, mod)
    result = mod.build_mods(['film-sims'], Path(args.out), mode='image', in_place=False,
                            target_name='x100t-111', check=args.check)
    Path(args.out).mkdir(parents=True, exist_ok=True)
    name = 'check-result.json' if args.check else 'build-result.json'
    (Path(args.out) / name).write_text(json.dumps(dict(overrides=changed, result=result), indent=1, default=str))
    print('ok' if result.get('ok', True) else 'NOT OK', sorted(result))


if __name__ == '__main__':
    main()
