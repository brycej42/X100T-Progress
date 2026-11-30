# SPDX-License-Identifier: GPL-2.0-or-later
"""A small write-back data cache model, for checking maintenance orders at the JPEG seam. Host only.

Shows whether a sequence of operations is logically correct for a write-back, write-allocate L1 beside
non-coherent DMA. It says nothing about the real X100T: line size, ways, sets, replacement, speculation,
store buffers and region attributes here are assumptions, and nothing here measures hardware.
"""
from dataclasses import dataclass, field

ALIAS = 0x40000000


@dataclass
class Line:
    tag: int
    data: bytearray
    dirty: bool = False


@dataclass
class Machine:
    """One CPU's cache and shared DRAM. Addresses below ALIAS are cacheable; alias addresses are not."""
    size: int = 1 << 16
    line: int = 32
    ways: int = 4
    memory: bytearray = field(default_factory=lambda: bytearray(1 << 20))

    def __post_init__(self):
        self.sets = self.size // (self.line * self.ways)
        self.lines = [[] for _ in range(self.sets)]
        self.operations = 0

    def index(self, address):
        return (address // self.line) % self.sets

    def base(self, address):
        return address - address % self.line

    def find(self, address):
        base = self.base(address)
        return next((line for line in self.lines[self.index(address)] if line.tag == base), None)

    def writeback(self, line):
        self.memory[line.tag:line.tag + self.line] = line.data
        line.dirty = False

    def fill(self, address):
        line = self.find(address)
        if line:
            return line
        bucket = self.lines[self.index(address)]
        if len(bucket) >= self.ways:
            victim = bucket.pop(0)
            if victim.dirty:
                self.writeback(victim)
        base = self.base(address)
        line = Line(base, bytearray(self.memory[base:base + self.line]))
        bucket.append(line)
        return line

    # CPU accesses.
    def read(self, address):
        if address >= ALIAS:
            return self.memory[address - ALIAS]
        line = self.fill(address)
        return line.data[address % self.line]

    def write(self, address, value):
        if address >= ALIAS:
            self.memory[address - ALIAS] = value
            return
        line = self.fill(address)
        line.data[address % self.line] = value
        line.dirty = True

    # Maintenance by range. Each touches whole lines, as DCCMVAC and friends do.
    def spans(self, address, size):
        return range(self.base(address), address + size, self.line)

    def clean(self, address, size):
        for at in self.spans(address, size):
            self.operations += 1
            line = self.find(at)
            if line and line.dirty:
                self.writeback(line)

    def invalidate(self, address, size):
        for at in self.spans(address, size):
            self.operations += 1
            line = self.find(at)
            if line:
                self.lines[self.index(at)].remove(line)

    def clean_invalidate(self, address, size):
        self.clean(address, size)
        self.invalidate(address, size)

    def clean_invalidate_all(self):
        for bucket in self.lines:
            self.operations += self.ways
            for line in bucket:
                if line.dirty:
                    self.writeback(line)
            bucket.clear()

    def clean_all(self):
        for bucket in self.lines:
            self.operations += self.ways
            for line in bucket:
                if line.dirty:
                    self.writeback(line)

    # Devices see DRAM only.
    def dma_write(self, address, data):
        self.memory[address:address + len(data)] = data

    def dma_read(self, address, size):
        return bytes(self.memory[address:address + size])


def effect(value):
    """A stand-in pixel change that depends on the input, so stale reads change the result."""
    return (value * 7 + 13) & 0xff


def process(machine, view, size):
    for offset in range(size):
        machine.write(view + offset, effect(machine.read(view + offset)))


STRATEGIES = {}


def strategy(function):
    STRATEGIES[function.__name__] = function
    return function


@strategy
def nothing(machine, plane, size):
    process(machine, plane, size)


@strategy
def clean_only_after(machine, plane, size):
    process(machine, plane, size)
    machine.clean(plane, size)


@strategy
def invalidate_only_before(machine, plane, size):
    machine.invalidate(plane, size)
    process(machine, plane, size)


@strategy
def per_line(machine, plane, size):
    """Line-exact range operations: clean+invalidate any partial edge, invalidate the rest."""
    machine.clean_invalidate(plane, size)
    process(machine, plane, size)
    machine.clean_invalidate(plane, size)


@strategy
def whole_cache(machine, plane, size):
    """Taylor's and stock's set/way shape."""
    machine.clean_invalidate_all()
    process(machine, plane, size)
    machine.clean_invalidate_all()


@strategy
def whole_cache_clean_last(machine, plane, size):
    """Ends with a clean only: leaves clean copies for the next shot unless it invalidates first."""
    machine.clean_invalidate_all()
    process(machine, plane, size)
    machine.clean_all()


@strategy
def uncached_alias(machine, plane, size):
    process(machine, plane + ALIAS, size)


@strategy
def mixed_views_unsafe(machine, plane, size):
    """First effect through the cached view, second through the alias, one clean at the end."""
    machine.clean_invalidate_all()
    process(machine, plane, size)
    process(machine, plane + ALIAS, size)
    machine.clean_invalidate_all()


@strategy
def mixed_views_cleaned(machine, plane, size):
    """The same two views with the required clean between them."""
    machine.clean_invalidate_all()
    process(machine, plane, size)
    machine.clean_invalidate_all()
    process(machine, plane + ALIAS, size)


def scenario(chosen, plane=0x1000, size=4096, shots=3, stale=True, neighbor_dirty=False, neighbor_after=False):
    """Returns the first failure, or None. Each shot: DMA develops, the strategy runs, DMA encodes."""
    machine = Machine()
    neighbor = plane - 8
    for shot in range(shots):
        if stale:
            for offset in range(0, size, 64):
                machine.read(plane + offset)  # Stale clean lines, as from an earlier use of the buffer.
        if neighbor_dirty and not neighbor_after:
            machine.write(neighbor, 0x5a)
        developed = bytes((index * 31 + shot * 17) & 0xff for index in range(size))
        machine.dma_write(plane, developed)
        if neighbor_dirty and neighbor_after:
            machine.write(neighbor, 0x5a)
        expected = bytes(effect(effect(value)) for value in developed) if chosen.__name__.startswith('mixed') else bytes(effect(value) for value in developed)
        chosen(machine, plane, size)
        got = machine.dma_read(plane, size)
        if got != expected:
            wrong = sum(a != b for a, b in zip(got, expected))
            return dict(shot=shot, wrong_bytes=wrong)
        if neighbor_dirty and machine.read(neighbor) != 0x5a:
            return dict(shot=shot, neighbor_lost=True)
    return None
