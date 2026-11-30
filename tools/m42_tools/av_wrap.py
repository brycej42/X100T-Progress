# SPDX-License-Identifier: GPL-2.0-or-later
"""M42: run a Python script under a first-in-line, observe-only vectored exception handler. Every access violation is
classified at fault time with VirtualQuery. A fault into a reserved (uncommitted) PAGE_EXECUTE_READWRITE region is
Unicorn's demand-commit of its code buffer (counted, then left to Unicorn). Any other fault is written immediately to
the record file with the faulting instruction, the registers, the module offset, and the return-address candidates
found on the native stack; the handler then continues the search, so the process behaves exactly as without it.
Nothing is handled or suppressed.

Usage: python -X faulthandler av_wrap.py RECORD.jsonl SCRIPT [ARGS ...]"""
import ctypes
import ctypes.wintypes as W
import json
import os
import runpy
import sys
import threading

k32 = ctypes.WinDLL('kernel32', use_last_error=True)
ACCESS_VIOLATION, MEM_RESERVE, PAGE_EXECUTE_READWRITE = 0xC0000005, 0x2000, 0x40
REGISTERS = dict(rax=0x78, rcx=0x80, rdx=0x88, rbx=0x90, rsp=0x98, rbp=0xA0, rsi=0xA8, rdi=0xB0, r8=0xB8, r9=0xC0,
                 r10=0xC8, r11=0xD0, r12=0xD8, r13=0xE0, r14=0xE8, r15=0xF0, rip=0xF8)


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


HANDLER = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.POINTER(EXCEPTION_POINTERS))
k32.AddVectoredExceptionHandler.restype = ctypes.c_void_p
k32.AddVectoredExceptionHandler.argtypes = [W.ULONG, HANDLER]
k32.VirtualQuery.argtypes = [ctypes.c_void_p, ctypes.POINTER(MBI), ctypes.c_size_t]
k32.GetModuleHandleExW.argtypes = [W.DWORD, ctypes.c_void_p, ctypes.POINTER(W.HMODULE)]
k32.GetModuleFileNameW.argtypes = [W.HMODULE, W.LPWSTR, W.DWORD]
COMMIT_BYTES = 1024 * 4096  # Unicorn's COMMIT_COUNT pages per exception (translate-all.c)


def reservation_end(base):
    """End of the allocation that starts at base: walk its regions until the allocation base changes."""
    at = base
    while True:
        m = region(at)
        if m is None or (m.AllocationBase or 0) != base:
            return at
        at = (m.BaseAddress or 0) + m.RegionSize


counts = dict(code_buffer_commits=0, other=0)
record_fd = None


def module_of(address):
    h = W.HMODULE()
    if not k32.GetModuleHandleExW(0x4 | 0x2, ctypes.c_void_p(address), ctypes.byref(h)):
        return None, None
    buf = ctypes.create_unicode_buffer(520)
    k32.GetModuleFileNameW(h, buf, 520)
    return os.path.basename(buf.value), address - h.value


def region(address):
    m = MBI()
    if not k32.VirtualQuery(ctypes.c_void_p(address), ctypes.byref(m), ctypes.sizeof(m)):
        return None
    return m


def readable(address, size):
    m = region(address)
    return m is not None and m.State == 0x1000 and m.Protect not in (0x01, 0x100) and \
        address + size <= (m.BaseAddress or 0) + m.RegionSize


def disassemble(pc, count=8, before=48):
    import capstone
    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64)
    out = []
    if readable(pc - before, before + 64):
        data = ctypes.string_at(pc - before, before + 64)
        for start in range(before):  # find a decode that lands exactly on pc
            ins = list(md.disasm(data[start:], pc - before + start))
            if any(i.address == pc for i in ins):
                return ['%s%#x %s %s' % ('>' if i.address == pc else ' ', i.address, i.mnemonic, i.op_str)
                        for i in ins if i.address >= pc - 24][:count + 6]
    if readable(pc, 64):
        out = ['%#x %s %s' % (i.address, i.mnemonic, i.op_str) for i in md.disasm(ctypes.string_at(pc, 64), pc)][:count]
    return out


@HANDLER
def handler(pointers):
    r = pointers.contents.ExceptionRecord.contents
    if r.ExceptionCode != ACCESS_VIOLATION:
        return 0
    kind, address = r.ExceptionInformation[0], r.ExceptionInformation[1]
    m = region(address)
    if m is not None and m.State == MEM_RESERVE and m.AllocationProtect == PAGE_EXECUTE_READWRITE and kind == 1:
        counts['code_buffer_commits'] += 1
        base = m.AllocationBase or 0
        end = reservation_end(base)
        os.write(record_fd, (json.dumps(dict(kind='code-buffer-commit', sequence=counts['code_buffer_commits'],
                                             thread=threading.get_native_id(), address=hex(address),
                                             allocation_base=hex(base), offset=hex(address - base),
                                             reservation_bytes=hex(end - base),
                                             commit_request_end_past_reservation=address + COMMIT_BYTES > end)) + '\n').encode())
        return 0
    counts['other'] += 1
    try:
        ctx = pointers.contents.ContextRecord
        regs = {n: ctypes.c_uint64.from_address(ctx + o).value for n, o in REGISTERS.items()}
        pc = r.ExceptionAddress or 0
        name, offset = module_of(pc)
        stack = []
        if readable(regs['rsp'], 8 * 512):
            for k in range(512):
                value = ctypes.c_uint64.from_address(regs['rsp'] + 8 * k).value
                mod, off = module_of(value) if value > 0x10000 else (None, None)
                if mod:
                    stack.append(dict(slot=k, module=mod, offset=hex(off)))
        entry = dict(kind='other', sequence=counts['other'], thread=threading.get_native_id(), pc=hex(pc), module=name,
                     module_offset=hex(offset) if offset is not None else None,
                     access={0: 'read', 1: 'write', 8: 'execute'}.get(kind, kind), address=hex(address),
                     region=None if m is None else dict(state=hex(m.State), protect=hex(m.Protect),
                                                         allocation_base=hex(m.AllocationBase or 0),
                                                         allocation_protect=hex(m.AllocationProtect), type=hex(m.Type)),
                     registers={k: hex(v) for k, v in regs.items()}, code=disassemble(pc), stack_return_candidates=stack[:64],
                     code_buffer_commits_so_far=counts['code_buffer_commits'])
        os.write(record_fd, (json.dumps(entry) + '\n').encode())
    except Exception as error:  # the record is best effort; never change the process outcome
        os.write(record_fd, (json.dumps(dict(record_error=repr(error))) + '\n').encode())
    return 0


def main():
    global record_fd
    record_fd = os.open(sys.argv[1], os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_BINARY)
    assert k32.AddVectoredExceptionHandler(1, handler)
    script = sys.argv[2]
    sys.argv = sys.argv[2:]
    sys.path.insert(0, os.path.dirname(os.path.abspath(script)))
    try:
        runpy.run_path(script, run_name='__main__')
    finally:
        os.write(record_fd, (json.dumps(dict(summary=counts)) + '\n').encode())
        os.close(record_fd)


if __name__ == '__main__':
    main()
