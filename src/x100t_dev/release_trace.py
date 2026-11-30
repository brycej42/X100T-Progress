# SPDX-License-Identifier: GPL-2.0-or-later
"""Log stock release signals: UI notifications and REC state machines, by change.

Passive memory reads between run slices. X70 and X100T addresses were located from
code references (film_tables.locate); nothing here drives the firmware.
"""
import json

LAYOUT = {'x70-110': dict(packet=0xcb05d8, machines=0x1624240), 'x100t-111': dict(packet=0xcac0b8, machines=0x162c0d8)}
MACHINES = 64
SLICE = 150_000


class Trace:
    def __init__(self, board, firmware):
        self.board, self.layout, self.events = board, LAYOUT[firmware], []
        self.packet = None
        self.states = None
        self.stage = 'idle'

    def mark(self, stage):
        self.stage = stage
        self.events.append(dict(kind='stage', stage=stage, tick=self.board.virtual_ticks,
                                instructions=self.board.instructions))

    def sample(self):
        read = self.board.inspect_memory
        packet = bytes(read(self.layout['packet'], 8))
        if packet != self.packet:
            event, token = int.from_bytes(packet[:4], 'little'), int.from_bytes(packet[4:], 'little')
            self.events.append(dict(kind='ui', stage=self.stage, tick=self.board.virtual_ticks, event=hex(event), token=hex(token)))
            self.packet = packet
        raw = bytes(read(self.layout['machines'], 2 * MACHINES))
        states = [int.from_bytes(raw[i:i + 2], 'little') for i in range(0, len(raw), 2)]
        if self.states is not None:
            for index, (old, new) in enumerate(zip(self.states, states)):
                if old != new:
                    self.events.append(dict(kind='rec', stage=self.stage, tick=self.board.virtual_ticks,
                                            machine=index, old=old, new=new))
        self.states = states

    def run(self, seconds):
        deadline = self.board.virtual_ticks + int(seconds * 12_000_000)
        while self.board.virtual_ticks < deadline:
            self.board.run(SLICE)
            self.sample()

    def save(self, path):
        path.write_text(json.dumps(dict(events=self.events, mmio=getattr(self, 'mmio', None)), indent=0))

    def watch(self):
        from tools.emulator.prepare.exr2 import MmioWindow
        self.board.begin_mmio_watch((MmioWindow(0xfff00000, 0xffffffff),), limit=6_000_000)
        self.watch_start = self.board.virtual_ticks

    def unwatch(self):
        pages = {}
        for row in self.board.end_mmio_watch():
            page = hex(row.address & ~0x3f)
            item = pages.setdefault(page, dict(reads=0, writes=0, first=None, last=None, pcs=set(), rejected=0))
            item['writes' if row.operation.value == 'write' else 'reads'] += 1
            ms = (row.tick - self.watch_start) // 12000
            item['first'] = ms if item['first'] is None else item['first']
            item['last'] = ms
            item['pcs'].add(hex(row.pc))
            item['rejected'] += not row.accepted
        self.mmio = {page: dict(item, pcs=sorted(item['pcs'])[:6]) for page, item in pages.items()}
