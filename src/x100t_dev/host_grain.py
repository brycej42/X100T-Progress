# SPDX-License-Identifier: GPL-2.0-or-later
"""Original host grain effect (M40), `x100t-host-grain-1`. A preview on finished images, not FujiMod's grain (which is
not public), not an in-camera effect and not the emulator's grain engine; no pixel equivalence is claimed.

    apply(input, output, strength, size, seed) -> record

Supported input: JPEG or PNG, mode RGB or L (other formats and modes are refused, not converted). Output: a new .jpg,
.jpeg or .png file; the input path and any existing file are refused, so the original is never written. Algorithm:
zero-mean Gaussian noise from numpy's PCG64 generator seeded with `seed`; 'large' grain is drawn at half resolution,
upsampled and box-blurred; the same noise is added to every channel (monochrome grain), scaled by `strength` (WEAK 4,
STRONG 8 levels of standard deviation) and by 4·y·(1−y) of the pixel's luminance y in 0..1, so highlights and shadows
get less grain. Metadata: EXIF and the ICC profile are copied unchanged; nothing is added. JPEG output is quality 95.
The same input, settings and seed give identical output bytes with the same Python, numpy and Pillow."""
import hashlib
from pathlib import Path

import numpy as np
from PIL import Image

ALGORITHM = 'x100t-host-grain-1'
STRENGTHS = {'weak': 4.0, 'strong': 8.0}
SIZES = ('small', 'large')
FORMATS = ('JPEG', 'PNG')
MODES = ('RGB', 'L')
OUTPUT_SUFFIXES = {'.jpg': 'JPEG', '.jpeg': 'JPEG', '.png': 'PNG'}


class GrainError(ValueError):
    pass


def _check(strength, size, seed):
    if strength not in STRENGTHS:
        raise GrainError('strength must be one of %s' % sorted(STRENGTHS))
    if size not in SIZES:
        raise GrainError('size must be one of %s' % (SIZES,))
    if type(seed) is not int or not 0 <= seed < 2 ** 63:
        raise GrainError('seed must be an integer 0..2**63-1')


def noise(shape, size, seed):
    rng = np.random.Generator(np.random.PCG64(seed))
    height, width = shape
    if size == 'small':
        field = rng.standard_normal((height, width))
    else:
        coarse = rng.standard_normal(((height + 1) // 2, (width + 1) // 2))
        field = np.repeat(np.repeat(coarse, 2, axis=0), 2, axis=1)[:height, :width]
        padded = np.pad(field, 1, mode='edge')
        field = sum(padded[dy:dy + height, dx:dx + width] for dy in range(3) for dx in range(3)) / 9.0
    std = field.std()
    return field / std if std > 0 else field


def apply(source, output, strength, size, seed):
    _check(strength, size, seed)
    source, output = Path(source), Path(output)
    if output.resolve() == source.resolve():
        raise GrainError('the output must not be the input file')
    if output.exists():
        raise GrainError('%s exists; not overwritten' % output)
    out_format = OUTPUT_SUFFIXES.get(output.suffix.lower())
    if out_format is None:
        raise GrainError('output must be .jpg, .jpeg or .png')
    data = source.read_bytes()
    image = Image.open(source)
    if image.format not in FORMATS:
        raise GrainError('input format %s is not supported (JPEG or PNG)' % image.format)
    if image.mode not in MODES:
        raise GrainError('input mode %s is not supported (RGB or L)' % image.mode)
    pixels = np.asarray(image, dtype=np.float64)
    luma = pixels if image.mode == 'L' else pixels @ np.array([0.299, 0.587, 0.114])
    y = luma / 255.0
    grain = STRENGTHS[strength] * 4.0 * y * (1.0 - y) * noise(luma.shape, size, seed)
    result = pixels + (grain if image.mode == 'L' else grain[..., None])
    result = np.clip(np.rint(result), 0, 255).astype(np.uint8)
    extra = {key: image.info[key] for key in ('exif', 'icc_profile') if key in image.info}
    options = dict(quality=95) if out_format == 'JPEG' else {}
    Image.fromarray(result, image.mode).save(output, format=out_format, **options, **extra)
    return dict(algorithm=ALGORITHM, input=str(source), output=str(output), strength=strength, size=size, seed=seed,
                input_sha256=hashlib.sha256(data).hexdigest(), output_sha256=hashlib.sha256(output.read_bytes()).hexdigest())
