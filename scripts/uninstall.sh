#!/usr/bin/env bash
set -euo pipefail

DATA_HOME="${XDG_DATA_HOME:-$HOME/.local/share}"
DESKTOP_FILE="$DATA_HOME/applications/roku-remote.desktop"

if [[ -f "$DESKTOP_FILE" ]]; then
    rm -- "$DESKTOP_FILE"
    printf 'Atalho removido: %s\n' "$DESKTOP_FILE"
else
    printf 'O atalho do Controle Roku não está instalado.\n'
fi

printf 'O ambiente virtual e os arquivos do projeto foram mantidos.\n'
