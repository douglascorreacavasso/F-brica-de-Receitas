#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
python -m PyInstaller --noconfirm --clean --onedir --windowed --name FabricaReceitas --add-data 'src/cenarios_base.json:.' --add-data 'src/icone.png:.' --add-data 'src/icone.ico:.' src/desktop.py
version=$(cat VERSION); arch=$(dpkg --print-architecture); staging=$(mktemp -d); trap 'rm -rf "$staging"' EXIT
mkdir -p "$staging/DEBIAN" "$staging/opt/fabrica-receitas" "$staging/usr/bin" "$staging/usr/share/applications" "$staging/usr/share/icons/hicolor/256x256/apps"
cp -a dist/FabricaReceitas/. "$staging/opt/fabrica-receitas/"
ln -s /opt/fabrica-receitas/FabricaReceitas "$staging/usr/bin/fabrica-receitas"
cp assets/icone.png "$staging/usr/share/icons/hicolor/256x256/apps/fabrica-receitas.png"
cat > "$staging/DEBIAN/control" <<CONTROL
Package: fabrica-receitas
Version: $version
Architecture: $arch
Maintainer: Douglas Corrêa Cavasso <douglas.cavasso@opet.edu.br>
Depends: libc6 (>= 2.35), libx11-6, libxext6, libxrender1, libfontconfig1, libfreetype6, libxft2, libxss1, libxau6, libxdmcp6
Description: Motor local de conhecimento procedural
  Aplicativo desktop com 12 motores e aulas opcionais.
CONTROL
cat > "$staging/usr/share/applications/fabrica-receitas.desktop" <<'DESKTOP'
[Desktop Entry]
Type=Application
Name=Fábrica de Receitas
Exec=fabrica-receitas
Icon=fabrica-receitas
Terminal=false
Categories=Education;Utility;
StartupWMClass=FabricaReceitas
DESKTOP
dpkg-deb --root-owner-group --build "$staging" "dist/FabricaReceitas-Linux-${arch}.deb"
# Teste real do pacote recém-instalado, em runner isolado.
sudo apt-get install -y "$(pwd)/dist/FabricaReceitas-Linux-${arch}.deb"
/usr/bin/fabrica-receitas --self-test "$RUNNER_TEMP/linux-selftest.json"
python scripts/check_selftest.py "$RUNNER_TEMP/linux-selftest.json"
xvfb-run -a /usr/bin/fabrica-receitas --ui-self-test "$RUNNER_TEMP/linux-ui-selftest.json"
python -c 'import json,sys; d=json.load(open(sys.argv[1],encoding="utf-8")); assert d["aulas"]==12 and d["abertura_operacional"] and d["catalogo_isolado"]' "$RUNNER_TEMP/linux-ui-selftest.json"
cp "$RUNNER_TEMP/linux-ui-selftest.json" dist/
sudo apt-get remove -y fabrica-receitas
test ! -e /usr/bin/fabrica-receitas
