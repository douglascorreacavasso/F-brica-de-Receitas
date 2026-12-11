#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
python packaging/build_unix.py
mkdir -p build-icons
python -c 'from PIL import Image; Image.open("assets/icone.png").save("build-icons/Fabrica.icns",format="ICNS")'
python -m PyInstaller --noconfirm --clean --onedir --windowed --name FabricaReceitas --icon build-icons/Fabrica.icns --osx-bundle-identifier br.com.douglascavasso.fabricareceitas --add-data 'src/cenarios_base.json:.' --add-data 'src/icone.png:.' --add-data 'src/icone.ico:.' src/desktop.py
version=$(cat VERSION); arch=$(uname -m)
# .pkg do aplicativo com runtime incorporado. Assinatura Apple Developer ID/notarização pendentes.
productbuild --component dist/FabricaReceitas.app /Applications "dist/FabricaReceitas-macOS-${arch}.pkg"
sudo installer -pkg "dist/FabricaReceitas-macOS-${arch}.pkg" -target /
/Applications/FabricaReceitas.app/Contents/MacOS/FabricaReceitas --self-test "$RUNNER_TEMP/mac-selftest.json"
python scripts/check_selftest.py "$RUNNER_TEMP/mac-selftest.json"
codesign --verify --deep --strict /Applications/FabricaReceitas.app
