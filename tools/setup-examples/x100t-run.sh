#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-or-later
# Canonical X100T emulator launcher (M40). Works from any fresh shell, with no manual setup:
#   bash <DEV>/x100t-run.sh [--log DIR] -- <python arguments>
# It sources env.sh and fork_env.sh in this same shell, then runs x100t_dev.launch, which verifies the complete
# SHA-256 of the fork's emulator, records the launch and returns the child's real exit status.
set -u
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
workspace="$(cd "$here/../.." && pwd)"
cd "$workspace" || exit 70
# shellcheck source=/dev/null
. "$here/env.sh" >/dev/null || exit 71
# shellcheck source=/dev/null
. "$here/fork_env.sh" >/dev/null || exit 72
cd "$here" || exit 73
# exec: no extra shell layer. Git Bash reports statuses modulo 256; the full status (for example 0xC0000005) is
# returned by x100t_dev.launch itself and always written to its launch record.
exec python -m x100t_dev.launch "$@"
