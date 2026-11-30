# SPDX-License-Identifier: GPL-2.0-or-later
"""M45: bounded injection of the reference chart (test_chart.py) into the still plane, after the warp and before the
still pass. Replaces M44's route, which wrote at a fixed address (0x46a0e7c0) and, in RAW+JPEG mode where the plane is
0x30 later, displaced the chart and overwrote 48 bytes before the plane (X100T_M44_IMAGE_QUALITY.md).

The descriptor comes from stock's primary request: the packet at request + 0xa0 + 0x3c, whose words 4-7 are the plane
pointer, the pitch in half-words, the width and the height. These are the fields the mod's pass validates at begin
(mod/x100t_still_effects.c). The value stock last wrote to the warp source register is recorded beside them. The
injection refuses, writing nothing, unless:
- width is 4896 and height 3264 (the chart's size; every M43 size uses this plane);
- the pitch is between 2 x width and 9888 (the verified bounds) and even;
- the plane is non-null, 16-byte aligned, and its physical span lies inside stock's recording reservation
  [0x039c4000, 0x1ff4aa60) (X100T_JPEG_SEAM.md).

Only each row's active bytes (2 x width) are written: never the row padding, never anything before or after the
plane. The route reads, without writing, 64 bytes before the plane, 64 bytes after its last active byte, and every
row's padding, before and after the injection, and refuses the run if any of them changed. Host-side, emulated memory
only."""
import hashlib
import struct

import numpy as np

from . import test_chart

PRIMARY = 0x179aea4                       # stock's primary request (still_effects.encode_record)
PACKET = PRIMARY + 0xa0 + 0x3c
UNCACHED = 0x40000000                     # inferred alias bit: used only to compare addresses, never to choose one
RESERVATION = (0x039c4000, 0x1ff4aa60)
MAX_PITCH, GUARD = 9888, 64


class RouteRefused(RuntimeError):
    pass


def descriptor(board):
    words = struct.unpack('<8I', bytes(board.inspect_memory(PACKET, 32)))
    return dict(plane=words[4], pitch=words[5] * 2, width=words[6], height=words[7], packet=[hex(w) for w in words])


def validate(d):
    """The reason the descriptor is refused, or None."""
    plane, pitch, width, height = d['plane'], d['pitch'], d['width'], d['height']
    if (width, height) != (test_chart.WIDTH, test_chart.HEIGHT):
        return 'size %dx%d is not the chart size' % (width, height)
    if pitch & 1 or not 2 * width <= pitch <= MAX_PITCH:
        return 'pitch %d outside [%d, %d]' % (pitch, 2 * width, MAX_PITCH)
    if not plane or plane & 15:
        return 'plane %#x null or unaligned' % plane
    start = plane & ~UNCACHED
    end = start + (height - 1) * pitch + 2 * width
    if not (RESERVATION[0] <= start and end <= RESERVATION[1]):
        return 'plane span [%#x, %#x) outside the recording reservation' % (start, end)
    return None


def _observed(board, d):
    plane, pitch, width, height = d['plane'], d['pitch'], d['width'], d['height']
    last = plane + (height - 1) * pitch + 2 * width
    padding = b''.join(bytes(board.inspect_memory(plane + r * pitch + 2 * width, pitch - 2 * width))
                       for r in range(height - 1)) if pitch > 2 * width else b''
    return dict(before=hashlib.sha256(bytes(board.inspect_memory(plane - GUARD, GUARD))).hexdigest(),
                after=hashlib.sha256(bytes(board.inspect_memory(last, GUARD))).hexdigest(),
                padding=hashlib.sha256(padding).hexdigest())


STEP, LIMIT = 10_000, 400_000_000


def wait_for_descriptor(board, passes_entered):
    """Advance the board in small slices until stock fills the primary request, by reading memory only (no PC hooks).
    M45 runs found the request still empty at the warp. Returns (descriptor, instructions waited); refuses if the
    still pass has already begun (passes_entered() changed), or if the request stays empty."""
    entered, start = passes_entered(), board.instructions
    while board.instructions - start < LIMIT:
        d = descriptor(board)
        if d['plane'] or d['width']:
            if passes_entered() != entered:
                raise RouteRefused('the still pass began before the descriptor was seen ' + repr(d))
            return d, board.instructions - start
        board.run(STEP)
    raise RouteRefused('the primary request stayed empty for %d instructions after the warp' % LIMIT)


def inject(board, warp_rows, passes_entered):
    """Write the chart into the plane the descriptor names. Returns the evidence; raises RouteRefused."""
    d, waited = wait_for_descriptor(board, passes_entered)
    d['waited_instructions'] = waited
    sources = [int(r[1], 16) for r in warp_rows if int(r[0], 16) == 0xfff65010]
    d['warp_source'] = hex(sources[-1]) if sources else None
    reason = validate(d)
    if reason:
        raise RouteRefused(reason + ' ' + repr(d))
    before = _observed(board, d)
    y, cb, cr = test_chart.chart()
    row = np.empty((test_chart.HEIGHT, test_chart.WIDTH // 2, 4), np.uint8)
    row[:, :, 0], row[:, :, 1], row[:, :, 2], row[:, :, 3] = y[:, 0::2], y[:, 1::2], cb[:, 0::2], cr[:, 0::2]
    for r in range(d['height']):
        board.write_memory(d['plane'] + r * d['pitch'], row[r].tobytes())
    after = _observed(board, d)
    if after != before:
        raise RouteRefused('memory outside the active plane changed: %r -> %r' % (before, after))
    active = b''.join(bytes(board.inspect_memory(d['plane'] + r * d['pitch'], 2 * d['width'])) for r in range(d['height']))
    return dict(descriptor={k: (hex(v) if isinstance(v, int) else v) for k, v in d.items()}, observed=before,
                outside_unchanged=True, active_sha256=hashlib.sha256(active).hexdigest(),
                chart_active_sha256=hashlib.sha256(row.tobytes()).hexdigest())
