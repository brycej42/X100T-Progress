# SPDX-License-Identifier: GPL-2.0-or-later
"""Apply and verify the X100T emulator patches against a FujiMod checkout.

Usage: python verify.py PATH_TO_FUJIMOD_CHECKOUT [--apply]

1. Checks that the checkout's HEAD is the base revision.
2. Runs `git apply --check` for every patch, in order.
3. With --apply, applies them and checks that each patched file's SHA-256 equals the file the X100T runs used.

Nothing is fetched and nothing is built. Building the emulator is FujiMod's own procedure; see README.md."""
import hashlib
import subprocess
import sys
from pathlib import Path

BASE = '8ecd0309ec162d01b399c48637f2fa80e9eee4e1'
HERE = Path(__file__).resolve().parent
PATCHES = sorted(HERE.glob('000*.patch'))
PATCHED = {  # SHA-256 of each file after all three patches; equal to the fork the sealed runs used
    'crates/emulator-graphics/src/render.rs': '8f8692527c365d5bf82158ff040dd5e571d956b5b147e9a90065acd758c94df8',
    'crates/emulator-exr2-gpu/src/lib.rs': '48d8769d68857ae34a837b50164963e54a0660f455bd420c6d1a62d1bccee467',
    'crates/emulator-exr2-i2c/src/secondary.rs': '530cfee1edcac73186a3ffb80099240b2928a697aa68e60e9acbccf04bf16411',
    'crates/emulator-exr2-isp-face/src/face_results.rs': 'af1d31461605c873eda8d178139ea2e30f55caa9efe2d85450d92575cfb3b6b7',
}


def git(checkout, *args):
    return subprocess.run(['git', '-C', str(checkout), *args], check=True, capture_output=True, text=True).stdout.strip()


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    checkout = Path(sys.argv[1]).resolve()
    head = git(checkout, 'rev-parse', 'HEAD')
    if head != BASE:
        sys.exit('refusing: HEAD is %s, the patches are for %s' % (head, BASE))
    for patch in PATCHES:
        git(checkout, 'apply', '--check', str(patch))
        print('applies:', patch.name)
    if '--apply' not in sys.argv[2:]:
        return
    for patch in PATCHES:
        git(checkout, 'apply', str(patch))
    bad = 0
    for rel, want in PATCHED.items():
        got = hashlib.sha256((checkout / rel).read_bytes()).hexdigest()
        print('%s %s' % ('match   ' if got == want else 'MISMATCH', rel))
        bad += got != want
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
