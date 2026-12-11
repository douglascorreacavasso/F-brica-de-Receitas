#!/bin/sh
set -eu
cd "$(dirname "$0")"
shasum -a 256 -c SHA256SUMS.txt
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
unzip -q FabricaReceitas-Setup-macOS.zip -d "$TMP"
sh "$TMP/Instalar Fabrica de Receitas.command" --verify
