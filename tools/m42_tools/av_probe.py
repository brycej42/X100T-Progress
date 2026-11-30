# SPDX-License-Identifier: GPL-2.0-or-later
"""M42: record every first-chance access violation in this process with a first-in-line vectored exception handler,
then classify each fault address with VirtualQuery. Stages run in one fresh process, separated so each fault is
attributed to a stage: import, native module load, board construction (stock), run N instructions, teardown, second
construction. Faulthandler is left as the caller chose (-X faulthandler or not); this probe does not suppress it.

Usage: python av_probe.py OUT.json [--instructions N] [--boards K]"""
import ctypes
import ctypes.wintypes as W
import gc
import json
import sys
import time
from pathlib import Path

k32 = ctypes.WinDLL('kernel32', use_last_error=True)
EXCEPTION_ACCESS_VIOLATION = 0xC0000005
MAX = 4096


class EXCEPTION_RECORD(ctypes.Structure):
    pass


EXCEPTION_RECORD._fields_ = [('ExceptionCode', W.DWORD), ('ExceptionFlags', W.DWORD),
                             ('ExceptionRecord', ctypes.POINTER(EXCEPTION_RECORD)), ('ExceptionAddress', ctypes.c_void_p),
                             ('NumberParameters', W.DWORD), ('ExceptionInformation', ctypes.c_size_t * 15)]


class EXCEPTION_POINTERS(ctypes.Structure):
    _fields_ = [('ExceptionRecord', ctypes.POINTER(EXCEPTION_RECORD)), ('ContextRecord', ctypes.c_void_p)]


class MBI(ctypes.Structure):
    _fields_ = [('BaseAddress', ctypes.c_void_p), ('AllocationBase', ctypes.c_void_p), ('AllocationProtect', W.DWORD),
                ('PartitionId', W.WORD), ('RegionSize', ctypes.c_size_t), ('State', W.DWORD), ('Protect', W.DWORD),
                ('Type', W.DWORD)]


records = (ctypes.c_uint64 * (MAX * 4))()
at_fault = (MBI * MAX)()
count = ctypes.c_long(0)
stage = ctypes.c_long(0)
HANDLER = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.POINTER(EXCEPTION_POINTERS))


@HANDLER
def handler(pointers):
    r = pointers.contents.ExceptionRecord.contents
    if r.ExceptionCode == EXCEPTION_ACCESS_VIOLATION:
        n = count.value
        if n < MAX:
            records[4 * n] = r.ExceptionAddress or 0
            records[4 * n + 1] = r.ExceptionInformation[0]
            records[4 * n + 2] = r.ExceptionInformation[1]
            records[4 * n + 3] = stage.value
            k32.VirtualQuery(ctypes.c_void_p(r.ExceptionInformation[1]), ctypes.byref(at_fault[n]), ctypes.sizeof(MBI))
        count.value = n + 1
    return 0  # EXCEPTION_CONTINUE_SEARCH: never handle, only observe


k32.AddVectoredExceptionHandler.restype = ctypes.c_void_p
k32.AddVectoredExceptionHandler.argtypes = [W.ULONG, HANDLER]
k32.VirtualQuery.argtypes = [ctypes.c_void_p, ctypes.POINTER(MBI), ctypes.c_size_t]
k32.GetModuleHandleExW.argtypes = [W.DWORD, ctypes.c_void_p, ctypes.POINTER(W.HMODULE)]
k32.GetModuleFileNameW.argtypes = [W.HMODULE, W.LPWSTR, W.DWORD]


def module_of(address):
    h = W.HMODULE()
    if not k32.GetModuleHandleExW(0x4 | 0x2, ctypes.c_void_p(address), ctypes.byref(h)):
        return None, None
    buf = ctypes.create_unicode_buffer(520)
    k32.GetModuleFileNameW(h, buf, 520)
    return buf.value, address - h.value


def describe(m):
    return dict(base=hex(m.BaseAddress or 0), size=hex(m.RegionSize), allocation_base=hex(m.AllocationBase or 0), allocation_protect=hex(m.AllocationProtect),
                state={0x1000: 'commit', 0x2000: 'reserve', 0x10000: 'free'}.get(m.State, hex(m.State)),
                protect=hex(m.Protect), type={0x20000: 'private', 0x40000: 'mapped', 0x1000000: 'image'}.get(m.Type, hex(m.Type)))


def code_at(pc):
    import capstone
    data = ctypes.string_at(pc, 16)
    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64)
    i = next(md.disasm(data, pc), None)
    return '%s %s' % (i.mnemonic, i.op_str) if i else data.hex()


STAGES = ['import x100t_dev', 'import fujimod native', 'board construction', 'run', 'teardown', 'second construction',
          'second run', 'second teardown']


def main():
    out = Path(sys.argv[1])
    n_ins = int(sys.argv[sys.argv.index('--instructions') + 1]) if '--instructions' in sys.argv else 2_000_000
    assert k32.AddVectoredExceptionHandler(1, handler)
    marks = []
    after = {}

    def mark(i):
        for n in range(len(after), min(count.value, MAX)):
            m = MBI()
            k32.VirtualQuery(ctypes.c_void_p(records[4 * n + 2]), ctypes.byref(m), ctypes.sizeof(m))
            after[n] = describe(m)
        stage.value = i
        marks.append((STAGES[i], count.value, time.time()))

    mark(0)
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    dev = Path(r'<DEV>')
    sys.path.insert(0, str(dev / 'src'))
    import x100t_dev  # noqa: F401  (selects and verifies the fork)
    from x100t_dev import emulator_identity
    mark(1)
    import fujimod._native as native
    identity = emulator_identity.identity()
    from x100t_dev import boot_probe
    results = []
    for k in range(2):
        mark(2 if k == 0 else 5)
        board, _ = boot_probe.build()
        mark(3 if k == 0 else 6)
        board.run(n_ins)
        results.append(dict(instructions=board.instructions))
        mark(4 if k == 0 else 7)
        del board
        gc.collect()
    marks.append(('end', count.value, time.time()))
    faults = []
    for i in range(min(count.value, MAX)):
        pc, kind, address, st = (records[4 * i + j] for j in range(4))
        path, offset = module_of(pc)
        faults.append(dict(stage=STAGES[st], pc=hex(pc), module=path, module_offset=hex(offset) if offset is not None else None,
                           access={0: 'read', 1: 'write', 8: 'execute'}.get(kind, kind), address=hex(address), at_fault=describe(at_fault[i]), after_handling=after.get(i),
                           code=code_at(pc)))
    out.write_text(json.dumps(dict(identity=identity, native=native.__file__, faulthandler=sys.flags.dev_mode or None,
                                   instructions_per_run=n_ins, runs=results, total=count.value,
                                   stages=[dict(stage=s, count_before=c) for s, c, _ in marks], faults=faults), indent=1))
    print(count.value, 'access violations observed')


if __name__ == '__main__':
    main()
