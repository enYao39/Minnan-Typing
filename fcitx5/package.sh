#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-only
# Run in the repository root, using a build configured for the system prefix.
set -eu
build=${1:-build}
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cmake --build "$build"
DESTDIR="$tmp" cmake --install "$build"
test -f "$tmp/usr/lib64/fcitx5/libtsuanlo.so"
test -f "$tmp/usr/share/fcitx5/tsuanlo/words.tsv"
test -f "$tmp/usr/share/fcitx5/tsuanlo/priority.tsv"
test -f "$tmp/usr/share/fcitx5/tsuanlo/simplified.tsv"
# Ship the sources actually built, including local changes. Keep the web
# exercises, experimental corpora and personal dictionaries out of this package.
src="$tmp/source/fcitx5"
mkdir -p "$src/data"
(
    cd fcitx5
    cp CMakeLists.txt LICENSE NOTICE.md README.md addon.conf inputmethod.conf \
        tsuanlo.cpp decoder.cpp decoder.h smoke.cpp evaluate.cpp daily.txt \
        package.sh test.sh "$src/"
    cp data/syllables.tsv data/words.tsv data/priority.tsv data/simplified.tsv \
        data/OpenCC-LICENSE.txt "$src/data/"
)
tar -czf minnan-typing-fcitx5-fedora45-x86_64.tar.gz -C "$tmp" usr source
