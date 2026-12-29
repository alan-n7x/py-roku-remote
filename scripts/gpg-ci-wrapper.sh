#!/usr/bin/env bash
# Wrapper de assinatura GPG não interativa para o GitHub Actions.
set -euo pipefail

if [[ -z "${GPG_PASSPHRASE:-}" ]]; then
    printf 'GPG_PASSPHRASE não está definida.\n' >&2
    exit 1
fi

exec gpg --batch --yes --pinentry-mode loopback --passphrase "$GPG_PASSPHRASE" "$@"
