# SPDX-License-Identifier: GPL-2.0-or-later
# After env.sh: use the local fork of the native emulator (usbcharge bank at bus 1 address 10).
export PYTHONPATH="$(cygpath -m "$PWD/.tools/x100t-dev/fork/fujimod/bindings/python/python");$PYTHONPATH"
