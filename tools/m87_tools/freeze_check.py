# SPDX-License-Identifier: GPL-2.0-or-later
"""M87 (X100T_M87_FINAL_REGRESSION.md): the final regression's file differences that M82's freeze_categories.py cannot place.

That tool names each host test's build folder. Four tests new in M87 have folders of their own, three of them inside this milestone's
evidence folder, where any change counts as a changed input. Its result is kept as written; this check examines the four:

  - each is the program that one named test compiles, and no source, test, input or record changed during the run;
  - each is built again here, by its test's own command, into a temporary folder: which sections of the program differ is listed;
  - built_before: the build time that, put back into the PE header and export table, gives the exact bytes from before the run. Possible only
    without debug information (phone_host); the others carry random temporary names, and of their bytes before the run only the hash remains.

    python reports/m87_tools/freeze_check.py reports/m87-prov/final      (-> freeze-check.json there)"""
import hashlib
import importlib
import json
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m87_tools import DEV  # noqa: E402  (installs the write guard)

sys.path.insert(0, str(DEV / 'tests'))
TESTS = {'reports/m87-prov/host-framing/framing_style_host.exe': 'test_m87_framing', 'reports/m87-prov/host-settings/settings_file_host.exe': 'test_m87_settings_file',
         'reports/m87-prov/host-shooting/shooting_host.exe': 'test_m87_shooting', 'reports/phone-host/phone_host.exe': 'test_m87_phone_copy'}
INPUTS = ('adapted/', 'mod/', 'src/', 'tests/', 'experimental/', 'records/')
DAYS = 3


class Built(Exception):
    pass


def rebuild(test, folder):
    """The test's own fixture, stopped after its compiler call; its program goes to `folder`."""
    module, real = importlib.import_module(test), subprocess.run
    module.WORK = folder

    def compile_only(command, **options):
        done = real(command, **options)
        assert done.returncode == 0, done.stderr
        raise Built
    subprocess.run = compile_only
    try:
        for value in list(vars(module).values()):
            fixture = getattr(value, '__wrapped__', None) or getattr(value, '_fixture_function', None)
            if fixture:
                try:
                    made = fixture(*[None] * fixture.__code__.co_argcount)
                    next(made)
                except Built:
                    return
                except (TypeError, AttributeError):
                    continue
    finally:
        subprocess.run = real
    raise SystemExit(f'{test}: no compiler call')


def sections(data):
    pe = struct.unpack_from('<I', data, 0x3C)[0]
    count, optional = struct.unpack_from('<H', data, pe + 6)[0], struct.unpack_from('<H', data, pe + 20)[0]
    out = {'': data[:pe + 24 + optional]}
    for i in range(count):
        name, _, _, size, at = struct.unpack_from('<8sIIII', data, pe + 24 + optional + i * 40)
        out[name.rstrip(b'\0').decode()] = data[at:at + size]
    return out


def built_before(data, other, before):
    """phone_host: the two places where a rebuild differs hold the build time; the earlier second that gives the earlier bytes."""
    stamp = data[(pe := struct.unpack_from('<I', data, 0x3C)[0]) + 8:pe + 12]
    places = [i for i in range(len(data) - 3) if data[i:i + 4] == stamp]
    blank, blank2 = bytearray(data), bytearray(other)
    for i in places:
        blank[i:i + 4] = blank2[i:i + 4] = bytes(4)
    if blank != blank2:
        return None
    now = struct.unpack('<I', stamp)[0]
    for second in range(now, now - DAYS * 86400, -1):
        for i in places:
            struct.pack_into('<I', blank, i, second)
        if hashlib.sha256(blank).hexdigest() == before:
            return second
    return None


def main(run):
    run = Path(run).resolve()
    a, b = (json.loads((run / f'freeze-{n}.json').read_text()) for n in ('before', 'after'))
    out = []
    with tempfile.TemporaryDirectory() as folder:
        for r in json.loads((run / 'freeze-categories.json').read_text())['rows']:
            path = r['path']
            if r['category'] not in ('IMMUTABLE INPUT', 'UNEXPECTED'):
                continue
            rebuild(TESTS[path], Path(folder))              # an unknown path stops here
            data, again = (DEV / path).read_bytes(), (Path(folder) / Path(path).name).read_bytes()
            x, y = sections(data), sections(again)
            out.append(dict(path=path, test=f'tests/{TESTS[path]}.py', unchanged_since_run=hashlib.sha256(data).hexdigest() == b[path],
                            code_equal=x['.text'] == y['.text'], data_equal=x.get('.data') == y.get('.data'),
                            sections_that_differ=[k or 'header' for k in x if x[k] != y.get(k)], built_before=built_before(data, again, a[path])))
    changed = [k for k in set(a) | set(b) if k.startswith(INPUTS) and a.get(k) != b.get(k)]
    ok = not changed and all(r['unchanged_since_run'] and r['code_equal'] and r['data_equal'] for r in out)
    (run / 'freeze-check.json').write_bytes(json.dumps(dict(files=out, changed_inputs=changed, only_rebuilt_test_programs=ok), indent=1).encode() + b'\n')
    print(json.dumps(out, indent=1), 'changed inputs', changed, 'only rebuilt test programs', ok)


if __name__ == '__main__':
    main(sys.argv[1])
