# SPDX-License-Identifier: GPL-2.0-or-later
"""Complete Unicorn's on-demand commit of its translated-code buffer when the commit would cross the buffer's end.

On Windows, the fork's Unicorn (crates/emulator-cpu-unicorn/vendor/unicorn/qemu/accel/tcg/translate-all.c,
code_gen_buffer_handler) reserves each core's translation cache (128 MiB, TRANSLATION_CACHE_BYTES) and commits it
4 MiB at a time from a vectored exception handler. Near the end it intends to "commit all instead", but computes
size = base_end - base, which is still 4 MiB. When the faulting write lies in the last 4 MiB, that request runs past
the reservation, VirtualAlloc fails, the handler passes the fault on and the process dies with 0xC0000005
(X100T_M42_NATIVE_EXCEPTIONS.md: the M38-M40 shutdown crash).

This handler acts only in that case: an access-violation write into a Unicorn code buffer (a private allocation of
exactly the translation cache size, reserved PAGE_EXECUTE_READWRITE, whose first page Unicorn committed when it
wrote its prologue), at a reserved, uncommitted page, where a 4 MiB request would end past the allocation. Like
Unicorn's own handler, it judges the faulting address, not the faulting code: M43 recorded the crossing write made by
ucrtbase.dll's memory copy, which an earlier version (code in the native module only) refused, so that run still
crashed (X100T_M43_NATIVE_GRAIN.md). It commits from the faulting page to the allocation's end, the range Unicorn
meant, and resumes. Every other exception, and a commit that fails, continues to the next handler unchanged. The
protected fork is not modified."""
import ctypes
import ctypes.wintypes as W
import os
import sys

ACCESS_VIOLATION, WRITE = 0xC0000005, 1
MEM_COMMIT, MEM_RESERVE, MEM_PRIVATE, PAGE_EXECUTE_READWRITE = 0x1000, 0x2000, 0x20000, 0x40
UNICORN_COMMIT_BYTES = 1024 * 4096  # COMMIT_COUNT pages per exception in translate-all.c
UNICORN_BUFFER_BYTES = 128 << 20    # TRANSLATION_CACHE_BYTES, crates/emulator/src/board/factory.rs
PAGE = 4096
CONTINUE_EXECUTION, CONTINUE_SEARCH = -1, 0


def decide(kind, address, state, allocation_protect, region_type, allocation_base, allocation_end, code_buffer):
    """The commit range (start, size) for a fault this module completes, or None to leave the fault alone.
    code_buffer: the allocation has Unicorn's code-buffer shape (size and committed first page)."""
    if not (kind == WRITE and code_buffer and state == MEM_RESERVE and allocation_protect == PAGE_EXECUTE_READWRITE
            and region_type == MEM_PRIVATE and allocation_base <= address < allocation_end
            and allocation_end - allocation_base == UNICORN_BUFFER_BYTES):
        return None
    if address + UNICORN_COMMIT_BYTES <= allocation_end:
        return None  # Unicorn's own request fits; let its handler commit it
    start = address & ~(PAGE - 1)
    return start, allocation_end - start


completed = []  # (address, start, size) per commit made here, for run records
_handler = None


def runtime():
    """The corrected runtime for run records (M43): the verified emulator, this module's source hash, whether the
    handler is installed, and every commit it completed in this process."""
    import hashlib
    from . import emulator_identity
    source = __file__
    with open(source, 'rb') as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    return dict(emulator=emulator_identity.identity(), code_buffer_commit=dict(
        path=os.path.relpath(source, os.path.join(os.path.dirname(source), '..', '..')).replace(os.sep, '/'),
        sha256=digest, installed=_handler is not None,
        completed=[dict(fault=hex(a), start=hex(s), bytes=hex(n)) for a, s, n in completed]))


def install(native_path):
    """Register the handler first in line. Windows only; idempotent."""
    global _handler
    if _handler is not None or sys.platform != 'win32':
        return
    k32 = ctypes.WinDLL('kernel32', use_last_error=True)

    class EXCEPTION_RECORD(ctypes.Structure):
        _fields_ = [('ExceptionCode', W.DWORD), ('ExceptionFlags', W.DWORD), ('ExceptionRecord', ctypes.c_void_p),
                    ('ExceptionAddress', ctypes.c_void_p), ('NumberParameters', W.DWORD),
                    ('ExceptionInformation', ctypes.c_size_t * 15)]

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
    k32.VirtualQuery.restype = ctypes.c_size_t
    k32.VirtualAlloc.argtypes = [ctypes.c_void_p, ctypes.c_size_t, W.DWORD, W.DWORD]
    k32.VirtualAlloc.restype = ctypes.c_void_p
    k32.GetModuleHandleExW.argtypes = [W.DWORD, ctypes.c_void_p, ctypes.POINTER(W.HMODULE)]
    k32.GetModuleHandleW.argtypes = [W.LPCWSTR]
    k32.GetModuleHandleW.restype = ctypes.c_void_p
    native_base = k32.GetModuleHandleW(str(native_path))
    if not native_base:
        raise OSError('the fujimod native module is not loaded: %s' % native_path)

    def query(address):
        m = MBI()
        return m if k32.VirtualQuery(ctypes.c_void_p(address), ctypes.byref(m), ctypes.sizeof(m)) else None

    def allocation_end(base):
        at = base
        while True:
            m = query(at)
            if m is None or (m.AllocationBase or 0) != base:
                return at
            at = (m.BaseAddress or 0) + m.RegionSize

    @HANDLER
    def handler(pointers):
        record = pointers.contents.ExceptionRecord.contents
        if record.ExceptionCode != ACCESS_VIOLATION or record.NumberParameters < 2:
            return CONTINUE_SEARCH
        module = W.HMODULE()
        in_native = bool(k32.GetModuleHandleExW(0x4 | 0x2, ctypes.c_void_p(record.ExceptionAddress or 0), ctypes.byref(module))) \
            and module.value == native_base
        kind, address = record.ExceptionInformation[0], record.ExceptionInformation[1]
        m = query(address)
        if m is None:
            return CONTINUE_SEARCH
        base = m.AllocationBase or 0
        first = query(base) if base else None
        code_buffer = first is not None and first.State == MEM_COMMIT and first.AllocationProtect == PAGE_EXECUTE_READWRITE
        plan = decide(kind, address, m.State, m.AllocationProtect, m.Type, base, allocation_end(base), code_buffer)
        if plan is None or not k32.VirtualAlloc(ctypes.c_void_p(plan[0]), plan[1], MEM_COMMIT, PAGE_EXECUTE_READWRITE):
            return CONTINUE_SEARCH
        completed.append((address, plan[0], plan[1]))
        os.write(2, ('x100t_dev.code_buffer_commit: fault %#x in allocation %#x by %s code; committed %#x bytes from %#x '
                     'to the allocation end\n' % (address, base, 'native' if in_native else 'other', plan[1], plan[0])).encode())
        return CONTINUE_EXECUTION

    if not k32.AddVectoredExceptionHandler(1, handler):
        raise OSError('AddVectoredExceptionHandler failed')
    _handler = handler
