#!/usr/bin/env bash
# Fetches the CC0 photo textures examples/photo_textures.pipe uses (from the three.js examples)
# and converts them to Radiance .hdr with tools/totex.py (needs Python with PIL) into
# examples/textures/, which git ignores. Colour photos are decoded from sRGB; roughness and
# bump maps are data and pass through (--linear).
set -eu
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
for f in hardwood2_diffuse hardwood2_bump hardwood2_roughness brick_diffuse brick_bump brick_roughness; do
    [ -s $f.hdr ] && continue
    curl -sfL -o "$tmp/$f.jpg" "https://raw.githubusercontent.com/mrdoob/three.js/dev/examples/textures/$f.jpg"
    case $f in *_diffuse) lin= ;; *) lin=--linear ;; esac
    python3 ../../tools/totex.py "$tmp/$f.jpg" $f.hdr $lin
done
ls -l *.hdr
