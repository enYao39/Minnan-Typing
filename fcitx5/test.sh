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
