#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
mkdir -p build-icons
python -c 'from PIL import Image; Image.open("assets/icone.png").save("build-icons/Fabrica.icns",format="ICNS")'
python -m PyInstaller --noconfirm --clean --onedir --windowed --name FabricaReceitas --icon build-icons/Fabrica.icns --osx-bundle-identifier br.com.douglascavasso.fabricareceitas --add-data 'src/cenarios_base.json:.' --add-data 'src/icone.png:.' --add-data 'src/icone.ico:.' src/desktop.py
version=$(cat VERSION); arch=$(uname -m)
# .pkg do aplicativo com runtime incorporado. Assinatura Apple Developer ID/notarização pendentes.
productbuild --component dist/FabricaReceitas.app /Applications "dist/FabricaReceitas-macOS-${arch}.pkg"
qa=$(mktemp -d "$RUNNER_TEMP/fabrica-qa.XXXXXX")/catalogo
python scripts/qa_catalog.py seed "$qa"
export FABRICA_DADOS="$qa/dados"
sudo installer -pkg "dist/FabricaReceitas-macOS-${arch}.pkg" -target /
/Applications/FabricaReceitas.app/Contents/MacOS/FabricaReceitas --self-test "$RUNNER_TEMP/mac-selftest.json"
python scripts/check_selftest.py "$RUNNER_TEMP/mac-selftest.json"
/Applications/FabricaReceitas.app/Contents/MacOS/FabricaReceitas --ui-self-test "$RUNNER_TEMP/mac-ui-selftest.json"
python -c 'import json,sys; d=json.load(open(sys.argv[1],encoding="utf-8")); assert d["aulas"]==12 and d["abertura_operacional"] and d["catalogo_isolado"]' "$RUNNER_TEMP/mac-ui-selftest.json"
cp "$RUNNER_TEMP/mac-ui-selftest.json" dist/
python scripts/qa_catalog.py check "$qa"
sudo installer -pkg "dist/FabricaReceitas-macOS-${arch}.pkg" -target /
python scripts/qa_catalog.py check "$qa"
/Applications/FabricaReceitas.app/Contents/MacOS/FabricaReceitas --self-test "$RUNNER_TEMP/mac-reinstall.json"
python scripts/check_selftest.py "$RUNNER_TEMP/mac-reinstall.json"
codesign --verify --deep --strict /Applications/FabricaReceitas.app
