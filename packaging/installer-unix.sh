#!/bin/sh
# Fábrica de Receitas — instalador autocontido (payload no final).
set -eu
umask 022
VERSION=35.0.0
OS=$(uname -s)
[ "$OS" = "__TARGET_OS__" ] || { echo "Instalador incompatível com $OS." >&2; exit 1; }
if [ "$OS" = Darwin ]; then
  BASE="$HOME/Library/Application Support/FabricaDeReceitas"
  DEST="$HOME/Applications/Fabrica de Receitas.app"
  SRCREL=Contents/Resources/src
else
  BASE="${XDG_DATA_HOME:-$HOME/.local/share}/FabricaDeReceitas"
  DEST="$BASE/app-$VERSION"
  SRCREL=src
fi
# Não executar instalador inteiro como root: somente o gerenciador de pacotes recebe sudo.
[ "$(id -u)" != 0 ] || { echo 'Execute como usuário normal; o instalador pede sudo apenas quando necessário.' >&2; exit 1; }
PY=''
check_python() {
  "$1" -c 'import sys, tkinter, sqlite3, json; assert sys.version_info >= (3,10)' >/dev/null 2>&1
}
find_python() {
  PY=''
  if [ "$OS" = Darwin ]; then
    for p in /Library/Frameworks/Python.framework/Versions/3.13/bin/python3 /Library/Frameworks/Python.framework/Versions/Current/bin/python3 /opt/homebrew/bin/python3 /usr/local/bin/python3; do
      if [ -x "$p" ] && check_python "$p"; then PY="$p"; return 0; fi
    done
  fi
  p=$(command -v python3 || true)
  if [ -n "$p" ] && check_python "$p"; then PY="$p"; return 0; fi
  return 1
}
TMP=''
cleanup() { if [ -n "$TMP" ]; then rm -rf -- "$TMP"; fi; }
trap cleanup EXIT
trap 'exit 130' INT TERM
run_test() {
  testfile=$(mktemp "${TMPDIR:-/tmp}/fabrica-selftest.XXXXXX")
  if "$PY" "$1/$SRCREL/desktop.py" --self-test "$testfile"; then cat "$testfile"; echo; rm -f "$testfile"; else rm -f "$testfile"; return 1; fi
}
if [ "${1:-}" = --verify ]; then
  find_python || { echo 'Runtime ausente. Execute a instalação novamente.' >&2; exit 1; }
  run_test "$DEST"; exit
fi
case "${1:-}" in ''|--no-launch) ;; *) echo 'Opção inválida' >&2; exit 2;; esac
printf 'Fábrica de Receitas %s | %s\n' "$VERSION" "$OS"
mkdir -p "$BASE" "$(dirname "$DEST")"
TMP=$(mktemp -d "$(dirname "$DEST")/.fabrica-install.XXXXXX")
if ! find_python; then
  echo 'Instalando as dependências Python, Tcl/Tk e SQLite necessárias.'
  if [ "$OS" = Darwin ]; then
    PKG="$TMP/python.pkg"
    /usr/bin/curl --fail --show-error --silent --proto '=https' --tlsv1.2 --max-time 600 -o "$PKG" 'https://www.python.org/ftp/python/3.13.13/python-3.13.13-macos11.pkg'
    actual=$(/usr/bin/shasum -a 256 "$PKG" | awk '{print $1}')
    [ "$actual" = a909cb655af5db67d5a90b3603437a1d58bec3446d624e4034e278ac62023cc9 ] || { echo 'SHA-256 divergente. Instalação cancelada.' >&2; exit 1; }
    /usr/sbin/pkgutil --check-signature "$PKG"
    sudo /usr/sbin/installer -pkg "$PKG" -target /
  elif command -v apt-get >/dev/null 2>&1; then
    sudo apt-get update; sudo apt-get install -y python3 python3-tk
  elif command -v dnf >/dev/null 2>&1; then
    sudo dnf install -y python3 python3-tkinter
  elif command -v pacman >/dev/null 2>&1; then
    sudo pacman -S --needed --noconfirm python tk
  elif command -v zypper >/dev/null 2>&1; then
    sudo zypper --non-interactive install python3 python3-tk
  else
    echo 'Distribuição sem gerenciador suportado. Instale Python 3.10+ com Tk via sua distribuição.' >&2; exit 1
  fi
  find_python || { echo 'Não foi possível obter Python >= 3.10 com Tk e SQLite. Atualize o sistema ou use o pacote nativo quando disponível.' >&2; exit 1; }
fi
mkdir "$TMP/app"
# Base64 é texto, para manter o instalador legível e executável sem arquivos auxiliares.
marker=$(awk '/^__FABRICA_PAYLOAD__$/ {print NR+1; exit}' "$0")
[ -n "$marker" ]
if [ "$OS" = Darwin ]; then tail -n +"$marker" "$0" | /usr/bin/base64 -D > "$TMP/payload.tar.gz"; else tail -n +"$marker" "$0" | base64 -d > "$TMP/payload.tar.gz"; fi
actual=$(if [ "$OS" = Darwin ]; then shasum -a 256 "$TMP/payload.tar.gz"; else sha256sum "$TMP/payload.tar.gz"; fi | awk '{print $1}')
[ "$actual" = '__PAYLOAD_SHA256__' ] || { echo 'Payload corrompido.' >&2; exit 1; }
tar -xzf "$TMP/payload.tar.gz" -C "$TMP/app"
if [ "$OS" = Darwin ]; then
  mkdir -p "$TMP/app/Contents/Resources" "$TMP/app/Contents/MacOS"
  mv "$TMP/app/src" "$TMP/app/Contents/Resources/src"
  mv "$TMP/app/Fabrica.icns" "$TMP/app/Contents/Resources/Fabrica.icns"
  mv "$TMP/app/Info.plist" "$TMP/app/Contents/Info.plist"
  cat > "$TMP/app/Contents/MacOS/FabricaReceitas" <<'LAUNCH'
#!/bin/sh
set -eu
D=$(CDPATH='' cd -- "$(dirname -- "$0")/../Resources" && pwd)
PY=$(cat "$D/python-path")
exec "$PY" "$D/src/desktop.py" "$@"
LAUNCH
  printf '%s\n' "$PY" > "$TMP/app/Contents/Resources/python-path"
  chmod +x "$TMP/app/Contents/MacOS/FabricaReceitas"
else
  printf '%s\n' "$PY" > "$TMP/app/python-path"
  cat > "$TMP/app/FabricaReceitas" <<'LAUNCH'
#!/bin/sh
set -eu
D=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
PY=$(cat "$D/python-path")
exec "$PY" "$D/src/desktop.py" "$@"
LAUNCH
  chmod +x "$TMP/app/FabricaReceitas"
fi
run_test "$TMP/app"
# Troca atômica, sem substituir dados do catálogo.
BACKUP="$DEST.backup"
[ ! -e "$BACKUP" ] || { echo 'Backup anterior encontrado; revise antes de reinstalar.' >&2; exit 1; }
if [ -e "$DEST" ]; then mv "$DEST" "$BACKUP"; fi
if ! mv "$TMP/app" "$DEST"; then [ ! -e "$BACKUP" ] || mv "$BACKUP" "$DEST"; exit 1; fi
[ ! -e "$BACKUP" ] || rm -rf -- "$BACKUP"
if [ "$OS" = Linux ]; then
  APPS="${XDG_DATA_HOME:-$HOME/.local/share}/applications"; mkdir -p "$APPS"
  # Desktop entry Exec: aspas e escapes conforme especificação; nunca interpola comandos.
  escaped=$(printf '%s' "$DEST/FabricaReceitas" | sed 's/[\\"`$]/\\&/g; s/%/%%/g')
  cat > "$APPS/fabrica-receitas.desktop" <<DESKTOP
[Desktop Entry]
Type=Application
Name=Fábrica de Receitas
Comment=Conhecimento procedural local
Exec="$escaped"
Icon=$DEST/src/icone.png
Terminal=false
Categories=Education;Utility;
StartupWMClass=FabricaReceitas
DESKTOP
  echo "Instalação concluída: $DEST/FabricaReceitas"
  if [ "${1:-}" != --no-launch ] && [ -n "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ]; then "$DEST/FabricaReceitas" >/dev/null 2>&1 & fi
else
  echo "Instalação concluída: $DEST"
  if [ "${1:-}" != --no-launch ]; then open "$DEST"; fi
fi
exit 0
__FABRICA_PAYLOAD__
