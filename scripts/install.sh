#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)"

if [[ ! -f "$PROJECT_DIR/pyproject.toml" ]]; then
    printf 'Não encontrei pyproject.toml em %s\n' "$PROJECT_DIR" >&2
    exit 1
fi

UV_BIN="$(command -v uv || true)"
if [[ -z "$UV_BIN" ]]; then
    for candidate in "/usr/bin/uv" "$HOME/.local/bin/uv" "$HOME/.cargo/bin/uv"; do
        if [[ -x "$candidate" ]]; then
            UV_BIN="$candidate"
            break
        fi
    done
fi

if [[ -z "$UV_BIN" ]]; then
    printf 'Não encontrei o uv. Instale-o primeiro com: sudo pacman -S python-uv\n' >&2
    exit 1
fi

printf 'Preparando o ambiente do Controle Roku...\n'
"$UV_BIN" sync --project "$PROJECT_DIR"

DATA_HOME="${XDG_DATA_HOME:-$HOME/.local/share}"
APPLICATIONS_DIR="$DATA_HOME/applications"
DESKTOP_FILE="$APPLICATIONS_DIR/roku-remote.desktop"
ICON_DIR="$DATA_HOME/icons/hicolor/512x512/apps"
ICON_FILE="$ICON_DIR/roku-remote.png"
mkdir -p "$APPLICATIONS_DIR"
install -Dm644 "$PROJECT_DIR/src/roku_remote/resources/roku-remote.png" "$ICON_FILE"

escape_exec_arg() {
    local value="$1"
    value="${value//\\/\\\\}"
    value="${value//\"/\\\"}"
    value="${value//\`/\\\`}"
    value="${value//\$/\\\$}"
    value="${value//%/%%}"
    printf '"%s"' "$value"
}

TEMP_FILE="$(mktemp "$APPLICATIONS_DIR/.roku-remote.XXXXXX")"
trap 'rm -f "$TEMP_FILE"' EXIT
cat > "$TEMP_FILE" <<EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=Controle Roku
Comment=Controle uma Roku pela rede local
Exec=$(escape_exec_arg "$UV_BIN") run roku-remote
Path=$PROJECT_DIR
Icon=roku-remote
Terminal=false
Categories=AudioVideo;Utility;
StartupNotify=true
EOF

chmod 755 "$TEMP_FILE"
mv -f "$TEMP_FILE" "$DESKTOP_FILE"
trap - EXIT

printf 'Atalho instalado: %s\n' "$DESKTOP_FILE"
printf 'Ícone instalado: %s\n' "$ICON_FILE"
printf 'Procure por “Controle Roku” no menu de aplicativos.\n'
