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
git archive --format=tar HEAD | tar -xf - -C "$tmp" --one-top-level=source
tar -czf tsuanlo-fcitx5-fedora45-x86_64.tar.gz -C "$tmp" usr source
