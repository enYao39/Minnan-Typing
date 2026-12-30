#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-only
set -eu
build=${1:-build}
cmake --build "$build" --target tsuanlo-smoke
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
DESTDIR="$tmp" cmake --install "$build"
export HOME="$tmp/home" XDG_CONFIG_HOME="$tmp/config" XDG_DATA_HOME="$tmp/data"
export FCITX_CONFIG_HOME="$tmp/config/fcitx5" FCITX_DATA_HOME="$tmp/data/fcitx5"
export FCITX_ADDON_DIRS="$(dirname "$(find "$tmp" -name libtsuanlo.so -print -quit)")"
export FCITX_DATA_DIRS="$(dirname "$(dirname "$(find "$tmp" -name words.tsv -print -quit)")")"
"$build/tsuanlo-smoke" --disable=all --enable=tsuanlo
dir="$FCITX_DATA_HOME/tsuanlo"
history="$dir/user.history.tsv"
# A completion is learned under its full spelling. No raw sentences, cancelled
# preedits, romanization commits, or private selections should appear.
cat > "$tmp/expected" <<'DATA'
gc	我	1
kixoaliv	今仔日	1
liho	汝好	1
lyqk	來去	2
zcxzh	泉州	2
zdyplu	食飯	2
DATA
diff -u "$tmp/expected" "$history"
test "$(stat -c %a "$history")" = 600
printf 'broken\nliho\t你好\t-1\n' >> "$history"
printf 'z\t字\nbad\nzcxzhlix\t泉州人\n' > "$dir/personal.tsv"
TSUANLO_TEST_RESTART=1 "$build/tsuanlo-smoke" --disable=all --enable=tsuanlo
