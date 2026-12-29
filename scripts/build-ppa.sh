#!/usr/bin/env bash
# Build a signed Debian source package ready to upload to a Launchpad PPA.
# Usage: scripts/build-ppa.sh [GPG_KEY_ID]
set -euo pipefail

PROJECT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)"
KEY_ID="${1:-}"

for tool in dpkg-buildpackage dpkg-parsechangelog; do
    if ! command -v "$tool" >/dev/null 2>&1; then
        printf 'Ferramenta ausente: %s. Instale com: sudo apt install devscripts debhelper dpkg-dev build-essential\n' "$tool" >&2
        exit 1
    fi
done

DEB_VERSION="$(dpkg-parsechangelog -l "$PROJECT_DIR/debian/changelog" -S Version)"
UPSTREAM_VERSION="${DEB_VERSION%-*}"
OUT_DIR="${PPA_OUT_DIR:-$PROJECT_DIR/dist-ppa}"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

mkdir -p "$WORK/orig/py-roku-remote-$UPSTREAM_VERSION" "$WORK/build/py-roku-remote-$UPSTREAM_VERSION"
for target in "$WORK/orig/py-roku-remote-$UPSTREAM_VERSION" "$WORK/build/py-roku-remote-$UPSTREAM_VERSION"; do
    tar -C "$PROJECT_DIR" \
        --exclude=.git --exclude=.venv --exclude=dist --exclude=dist-ppa \
        --exclude=__pycache__ --exclude='*.pyc' --exclude=./.directory --exclude=./roku-remote.desktop \
        -cf - . | tar -C "$target" -xf -
done
rm -rf "$WORK/orig/py-roku-remote-$UPSTREAM_VERSION/debian"
tar -C "$WORK/orig" -czf "$WORK/build/py-roku-remote_${UPSTREAM_VERSION}.orig.tar.gz" "py-roku-remote-$UPSTREAM_VERSION"

cd "$WORK/build/py-roku-remote-$UPSTREAM_VERSION"
SIGN_ARGS=(-S -sa --sign-backend=gpg)
if [[ -n "$KEY_ID" ]]; then
    SIGN_ARGS+=(-k"$KEY_ID")
fi
# No GitHub Actions a passphrase vem de um secret e a assinatura é não interativa.
if [[ -n "${GPG_PASSPHRASE:-}" && -x "$PROJECT_DIR/scripts/gpg-ci-wrapper.sh" ]]; then
    SIGN_ARGS+=(-p"$PROJECT_DIR/scripts/gpg-ci-wrapper.sh")
fi
dpkg-buildpackage "${SIGN_ARGS[@]}"

mkdir -p "$OUT_DIR"
rm -f "$OUT_DIR"/py-roku-remote_"${UPSTREAM_VERSION}"*
cp "$WORK/build"/py-roku-remote_"${DEB_VERSION}"_source.changes \
   "$WORK/build"/py-roku-remote_"${DEB_VERSION}"_source.buildinfo \
   "$WORK/build"/py-roku-remote_"${DEB_VERSION}".dsc \
   "$WORK/build"/py-roku-remote_"${DEB_VERSION}".debian.tar.xz \
   "$WORK/build"/py-roku-remote_"${UPSTREAM_VERSION}".orig.tar.gz \
   "$OUT_DIR"/

printf '\nPacote fonte pronto em %s\n' "$OUT_DIR"
printf 'Envie para o Launchpad com:\n  dput ppa:SEU_USUARIO/SUA_PPA %s\n' \
    "$OUT_DIR/py-roku-remote_${DEB_VERSION}_source.changes"
