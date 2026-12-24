# SPDX-License-Identifier: GPL-2.0-or-later
"""M86 copy of M85's framing_chart.py. M85 B-15 (X100T_M85_FRAMING.md): a calibrated camera-side scene for the emulated sensor, fed exactly where the
approved runner feeds its declared scenes (still_effects --film-scene: the sensor model, before live view and the
still pipeline alike). 720 x 480 scene pixels (3:2, the sensor's shape):

  * mid-gray ground (118) with a 1-pixel grid every 24 pixels (gray 160), a 2-pixel grid every 120 (white);
  * a central crosshair (white, 2 pixels) and circles of radius 60, 120 and 180 centered (white, 2 pixels);
  * corner markers: solid squares of 16 pixels, each a distinct color (red top-left, green top-right, blue
    bottom-left, yellow bottom-right);
  * edge ticks: for each added and stock ratio, the crop line of that ratio's centered crop drawn as short ticks
    of a distinct color at both ends of the line (top/bottom for wide ratios, left/right for narrow), so a
    displayed or saved frame shows which crop it holds;
  * a 4-pixel dark-gray (24) border round the scene (the known border; not black, so blanking stays distinct).

Everything is derived from the coordinates alone; the measurements (framing_measure.py) use the same functions."""
import numpy as np

W, H = 720, 480
RATIOS = {'3:2': (3, 2), '16:9': (16, 9), '1:1': (1, 1), '65:24': (65, 24), '17:6': (17, 6), '2.35:1': (47, 20),
          '4:3': (4, 3), '5:4': (5, 4), '7:6': (7, 6)}
TICK_COLORS = {'16:9': (255, 128, 0), '1:1': (0, 255, 255), '65:24': (255, 0, 255), '17:6': (128, 255, 0),
               '2.35:1': (0, 128, 255), '4:3': (255, 255, 255), '5:4': (255, 160, 160), '7:6': (160, 160, 255)}
CORNERS = {'tl': (255, 0, 0), 'tr': (0, 255, 0), 'bl': (0, 0, 255), 'br': (255, 255, 0)}
GROUND, MINOR, MAJOR, BORDER = 118, 160, 255, 24


def crop(ratio, w=W, h=H):
    """The centered crop (x, y, w, h) of ratio inside a w x h field, in exact (fractional) field units."""
    rw, rh = RATIOS[ratio] if isinstance(ratio, str) else ratio
    if rw * h > rh * w:
        ch = w * rh / rw
        return (0.0, (h - ch) / 2, float(w), ch)
    cw = h * rw / rh
    return ((w - cw) / 2, 0.0, cw, float(h))


def array():
    rgb = np.full((H, W, 3), GROUND, np.uint8)
    y, x = np.mgrid[0:H, 0:W]
    rgb[(x % 24 == 0) | (y % 24 == 0)] = MINOR
    rgb[(x % 120 < 2) | (y % 120 < 2)] = MAJOR
    cx, cy = W / 2, H / 2
    rgb[(abs(x + 0.5 - cx) <= 1) | (abs(y + 0.5 - cy) <= 1)] = MAJOR
    r = np.hypot(x + 0.5 - cx, y + 0.5 - cy)
    for radius in (60, 120, 180):
        rgb[abs(r - radius) <= 1] = MAJOR
    for ratio, color in TICK_COLORS.items():
        x0, y0, cw, ch = crop(ratio)
        if cw == W:                                 # wide: ticks on the top and bottom crop lines, both sides
            for line in (round(y0), round(y0 + ch) - 1):
                rgb[line, 8:40] = color
                rgb[line, W - 40:W - 8] = color
        else:
            for line in (round(x0), round(x0 + cw) - 1):
                rgb[8:40, line] = color
                rgb[H - 40:H - 8, line] = color
    for name, color in CORNERS.items():
        ys = slice(4, 20) if name[0] == 't' else slice(H - 20, H - 4)
        xs = slice(4, 20) if name[1] == 'l' else slice(W - 20, W - 4)
        rgb[ys, xs] = color
    rgb[:4], rgb[-4:], rgb[:, :4], rgb[:, -4:] = BORDER, BORDER, BORDER, BORDER
    return rgb


def scene(width=W, height=H, scale=1.0):
    """still_effects calls test_chart.film_scene(scale=...); this takes its place in the M85 recorder."""
    from PIL import Image
    assert (width, height) == (W, H)
    return Image.fromarray(np.clip(np.round(array() * scale), 0, 255).astype(np.uint8), 'RGB')
