# SPDX-License-Identifier: GPL-2.0-or-later
"""M75: measure a JPEG's geometry against the stock L 3:2 reference shot of the m75-geometry chart
(X100T_M75_GEOMETRY_VALIDATION.md). Read only.

    python reports/m75_tools/geometry_measure.py REFERENCE.JPG TEST.JPG [TEST.JPG...]

The chart's left strip encodes the row (green rises monotonically top to bottom) and its top strip the column (red
rises left to right). Through the camera's tone curve both stay monotonic, so the reference shot's strip profiles
invert: each test row's strip green is looked up in the reference's row profile, giving the reference row it shows;
likewise each test column through the top strip. A least-squares line through those pairs gives, per axis, the scale
(reference pixels per output pixel) and the reference coordinate of the output's first pixel. A centered crop has
scale 1 and an offset of (reference extent - output extent) / 2; a stretch shows as unequal scales. When a test image
does not contain a strip (a crop that removes the left 96 columns, say), that axis is reported as not measurable.
For unity-scale outputs the strip estimate is refined by searching +-16 pixels per measurable axis for the reference
region with the least mean absolute difference (sampled every 4th pixel), which is then reported in full: an exact
crop of the same development differs only by JPEG requantization."""
import json
import sys

import numpy as np
from PIL import Image

STRIP = 96          # chart strip of 48 scene pixels at sensor scale 2
BAND = (8, 56)      # sampled inside the strip: the scene slightly overfills the frame, so the strip is ~66 output pixels
FLOOR = 20.0        # strip values below this sit on the tone curve's dark plateau and are not inverted


def load(path):
    return np.asarray(Image.open(path).convert('RGB')).astype(np.float64)


def band(img):
    """BAND at L; M and S frames scale it with their width (the chart fills every size's frame)."""
    k = max(img.shape[1], img.shape[0] * 3 / 2) / 4896
    return max(1, int(BAND[0] * k)), max(2, int(BAND[1] * k))


def profile_rows(img):
    lo, hi = band(img)
    return img[:, lo:hi, 1].mean(axis=1)          # green of the left strip, per row


def profile_cols(img):
    lo, hi = band(img)
    return img[lo:hi, :, 0].mean(axis=0)          # red of the top strip, per column


def invert(reference, values, lo):
    """Positions in `reference` (a monotonic rising profile, valid from index lo) whose value equals each of values."""
    ref = np.maximum.accumulate(reference[lo:])
    idx = np.arange(lo, len(reference), dtype=np.float64)
    keep = np.concatenate([[True], np.diff(ref) > 0.5]) & (ref > FLOOR)   # strictly rising, above the plateau
    out = np.interp(values, ref[keep], idx[keep], left=np.nan, right=np.nan)
    out[values <= FLOOR] = np.nan
    return out


def fit(positions, valid):
    x = np.arange(len(positions), dtype=np.float64)[valid]
    y = positions[valid]
    if len(x) < 32:
        return None
    a, b = np.polyfit(x, y, 1)
    resid = y - (a * x + b)
    return dict(scale=round(float(a), 5), first=round(float(b), 2), last=round(float(a * (len(positions) - 1) + b), 2),
                residual_rms=round(float(np.sqrt((resid ** 2).mean())), 2), samples=int(len(x)))


def axis(ref_profile, test_profile, lo, edge):
    pos = invert(ref_profile, test_profile, lo)
    # strip values rise from near 0: ignore the first and last 2 % where the tone curve clips
    n = len(pos)
    valid = ~np.isnan(pos)
    valid[:max(edge, n // 50)] = False
    valid[n - max(edge, n // 50):] = False
    return fit(pos, valid)


def strip_present(img, rows):
    """The strip is present when its region is dark in red and blue (it encodes only one channel)."""
    lo, hi = band(img)
    region = img[:, lo:hi] if rows else img[lo:hi, STRIP:]
    other = (region[..., 0] + region[..., 2]).mean() / 2 if rows else (region[..., 1] + region[..., 2]).mean() / 2
    return other < 40


def measure(reference, test):
    ref, img = load(reference), load(test)
    out = dict(file=str(test), width=img.shape[1], height=img.shape[0])
    out['rows'] = axis(profile_rows(ref), profile_rows(img), STRIP, 8) if strip_present(img, True) else None
    out['cols'] = axis(profile_cols(ref), profile_cols(img), STRIP, 8) if strip_present(img, False) else None
    for name, extent, ref_extent in (('rows', img.shape[0], ref.shape[0]), ('cols', img.shape[1], ref.shape[1])):
        r = out[name]
        if r:
            r['centered_first'] = round((ref_extent - r['scale'] * extent) / 2, 2)
            r['center_error'] = round(r['first'] - r['centered_first'], 2)
    r, c = out['rows'], out['cols']
    # an axis with no strip in the test image is assumed full-frame and unity: the stock output spans it
    top = int(round(r['first'])) if r else 0
    left = int(round(c['first'])) if c else 0
    if (not r or abs(r['scale'] - 1) < 0.01) and (not c or abs(c['scale'] - 1) < 0.01) and \
            top + img.shape[0] <= ref.shape[0] and left + img.shape[1] <= ref.shape[1] and top >= 0 and left >= 0:
        best = None
        sub = img[::4, ::4]
        for dy in range(-16, 17) if r else (0,):
            for dx in range(-16, 17) if c else (0,):
                t, l = top + dy, left + dx
                if t < 0 or l < 0 or t + img.shape[0] > ref.shape[0] or l + img.shape[1] > ref.shape[1]:
                    continue
                d = float(np.abs(ref[t:t + img.shape[0]:4, l:l + img.shape[1]:4] - sub).mean())
                if best is None or d < best[0]:
                    best = (d, t, l)
        if best:
            _, top, left = best
            region = ref[top:top + img.shape[0], left:left + img.shape[1]]
            out['region'] = dict(top=top, left=left, centered_top=(ref.shape[0] - img.shape[0]) / 2,
                                 centered_left=(ref.shape[1] - img.shape[1]) / 2,
                                 mean_abs_difference=round(float(np.abs(region - img).mean()), 3),
                                 p99_abs_difference=float(np.percentile(np.abs(region - img), 99)),
                                 identical=bool(np.array_equal(region, img)))
    return out


def main():
    rows = [measure(sys.argv[1], t) for t in sys.argv[2:]]
    for r in rows:
        print(json.dumps(r))


if __name__ == '__main__':
    main()
