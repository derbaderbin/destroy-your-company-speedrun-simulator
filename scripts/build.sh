#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
export PATH="${HOME}/.blood/bin:${PATH}"
blood check
blood test
blood lint
mkdir -p dist
blood build speedrun --emit cdylib --target wasm32-unknown-unknown -o dist/game.wasm
cp web/index.html web/app.css web/host.js web/favicon.svg dist/
if [ -f web/og.png ]; then cp web/og.png dist/; fi
echo "built dist/"
ls -la dist
