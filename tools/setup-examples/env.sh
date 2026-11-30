# SPDX-License-Identifier: GPL-2.0-or-later
# Source from the workspace root, never from the reference checkout. User-scoped, Windows-native X100T toolchain.
case "$PWD" in */<PRIVATE_CHECKOUT>*) echo "Refusing: this is the reference checkout" >&2; return 1 2>/dev/null || exit 1;; esac
export R="$PWD" D="$PWD/.tools/x100t-dev"
export CARGO_HOME="$R/.tools/rust-native/cargo" RUSTUP_HOME="$R/.tools/rust-native/rustup"
export CARGO_TARGET_DIR="$D/target"
export PATH="$D/llvm-mingw-20261020-ucrt-x86_64/bin:$D/venv/Scripts:$CARGO_HOME/bin:$D/bin:$PATH"
export CC=clang CXX=clang++ AR=llvm-ar CMAKE_GENERATOR=Ninja
export RUSTFLAGS="-L native=<DEV>/python/cpython-3.14.8-windows-x86_64-none/libs"
export UV_PYTHON_INSTALL_DIR="$D/python" UV_CACHE_DIR="$D/uv-cache"
export RUSTC_WRAPPER=""   # the private upstream repository/.cargo points at a POSIX script that Windows cannot exec
W="$(cygpath -m "$R")"
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$W/fujimod/bindings/python/python;$W;$W/tools;$W/.tools/x100t-dev/src;$W/.tools/x100t-dev/shims"
export X100T_REAL_CMAKE="$W/.tools/x100t-dev/venv/Lib/site-packages/cmake/data/bin/cmake.exe" CMAKE="$W/.tools/x100t-dev/bin/cmakewrap.exe"
export X100T_JDK="<DEV>/jdk-21.0.13+9"
export PYTHONUTF8=1
export TMP="$D/tmp" TEMP="$D/tmp" TMPDIR="$D/tmp" PYTHONPYCACHEPREFIX="$D/tmp/pycache"
mkdir -p "$D/tmp"
