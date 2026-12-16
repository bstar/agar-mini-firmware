#!/usr/bin/env bash
# Fetch the pinned qmk_agar tree, apply this repo's patches and keymap, build, and write build/agar_mini_bstar.uf2.
# Needs only Nix: the toolchain comes from shell.sh.
set -euo pipefail
here=$(cd "$(dirname "$0")/.." && pwd)
qmk="$here/qmk"
QMK_REPO=https://github.com/djcastaldo/qmk_agar
QMK_COMMIT=f8a1673cf2dbc642091f9fe3228bbd2cfafeb57d

if [ ! -d "$qmk/.git" ]; then
    git init -q "$qmk"
    git -C "$qmk" remote add origin "$QMK_REPO"
    git -C "$qmk" fetch -q --depth 1 origin "$QMK_COMMIT"
    git -C "$qmk" checkout -q FETCH_HEAD
    git -C "$qmk" submodule update -q --init --depth 1 lib/chibios lib/chibios-contrib lib/lufa lib/printf
fi
[ "$(git -C "$qmk" rev-parse HEAD)" = "$QMK_COMMIT" ] || { echo "qmk/ is not at $QMK_COMMIT" >&2; exit 1; }

# Start from the pinned sources each time, so an updated patch applies cleanly over an older build.
git -C "$qmk" checkout -q -- keyboards platforms
for p in "$here"/patches/*.patch; do
    git -C "$qmk" apply "$p"
done
rm -rf "$qmk/keyboards/ydkb/unicore_f1/keymaps/agar_mini_bstar"
cp -r "$here/keymap/agar_mini_bstar" "$qmk/keyboards/ydkb/unicore_f1/keymaps/"

# GCC 15 turns several old-QMK warnings into errors; they are harmless in this tree.
(cd "$qmk" && "$here/shell.sh" make ydkb/unicore_f1:agar_mini_bstar SKIP_GIT=yes \
    EXTRAFLAGS="-Wno-error=implicit-function-declaration -Wno-error=incompatible-pointer-types -Wno-error=int-conversion")

mkdir -p "$here/build"
cp "$qmk/ydkb_unicore_f1_agar_mini_bstar.bin" "$here/build/"
python3 "$here/scripts/bin2uf2.py" "$here/build/ydkb_unicore_f1_agar_mini_bstar.bin" "$here/build/agar_mini_bstar.uf2"
echo "built $here/build/agar_mini_bstar.uf2"
