#!/usr/bin/env bash
# Fetches the campaign at the head these notes were made from, then builds every strategy variant from its patch.
# Run from this folder: bash setup.sh
set -euo pipefail
cd "$(dirname "$0")"
HEAD_SHA=aafda5b4c6c7b2895965ceee9ff869ad481bce4e
[ -d campaign ] || git clone -q https://github.com/makedotfun/sharpe-climb campaign
git -C campaign checkout -q "$HEAD_SHA"
mkdir -p v hist
echo '{"type":"module"}' | tee v/package.json hist/package.json > /dev/null
rm -rf v/head && cp -r campaign/strategy v/head
for p in variants/*.patch; do
  name=$(basename "$p" .patch)
  rm -rf "v/$name" && cp -r v/head "v/$name"
  patch -s -p1 -d "v/$name" < "$p"
done
# every version the campaign has credited, oldest first: hist/h0 is the seed, the last one the head
i=0
for c in $(git -C campaign log --reverse --format=%H "$HEAD_SHA" -- strategy); do
  rm -rf "hist/h$i" && mkdir "hist/h$i"
  git -C campaign archive "$c" strategy | tar x -C "hist/h$i" --strip-components=1
  i=$((i + 1))
done
# the head's own block reader, exported for the likelihood fits
sed "s#from './#from './v/head/#g; s/^function readBlocks/export function readBlocks/; s/^const FADING = 0.0005;/const FADING = 0;/" v/head/drift-phases.js > blocks.mjs
echo "ready: $(ls v | grep -vc package.json) strategies in v/, $i credited versions in hist/"
