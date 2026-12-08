#!/usr/bin/env bash
set -euo pipefail

DATA_HOME="${XDG_DATA_HOME:-$HOME/.local/share}"
DESKTOP_FILE="$DATA_HOME/applications/roku-remote.desktop"
ICON_FILE="$DATA_HOME/icons/hicolor/512x512/apps/roku-remote.png"

if [[ -f "$DESKTOP_FILE" ]]; then
    rm -- "$DESKTOP_FILE"
    printf 'Atalho removido: %s\n' "$DESKTOP_FILE"
else
    printf 'O atalho do Controle Roku não está instalado.\n'
fi

if [[ -f "$ICON_FILE" ]]; then
    rm -- "$ICON_FILE"
    printf 'Ícone removido: %s\n' "$ICON_FILE"
fi

printf 'O ambiente virtual e os arquivos do projeto foram mantidos.\n'
