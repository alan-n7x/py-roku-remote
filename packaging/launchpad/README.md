# Ubuntu / Launchpad PPA

This directory documents the Ubuntu package for `py-roku-remote`. The Debian packaging lives in `debian/` at the repository root and targets **Ubuntu 26.04 LTS (resolute)**, which ships PyQt6 6.10. Ubuntu 24.04 ships PyQt6 6.6, which cannot load the `.ui` enum syntax used by `mainwindow.ui` (that would need a separate compatibility change).

The package is published in the existing PPA `ppa:alan-n7x/tools` (<https://launchpad.net/~alan-n7x/+archive/ubuntu/tools>), which is enabled for Resolute (26.04) and Noble (24.04).

## What the package installs

- `/usr/bin/roku-remote`
- `/usr/lib/python3/dist-packages/roku_remote/` (Python package and resources)
- `/usr/share/applications/roku-remote.desktop`
- `/usr/share/icons/hicolor/512x512/apps/io.github.alan_n7x.py-roku-remote.png`
- docs in `/usr/share/doc/py-roku-remote/`

Dependencies: `python3 (>= 3.10)`, `python3-pyqt6` and `pyqt6-dev-tools` (Ubuntu ships the `PyQt6.uic` loader in `pyqt6-dev-tools`).

## Automated upload on tag (GitHub Actions)

To prepare the next release, run `scripts/bump-version.sh <version>`; it updates `pyproject.toml`, `uv.lock`, `debian/changelog`, `CHANGELOG.md` and the Flatpak metainfo together. With `--commit --tag --push` it also creates the release commit, tag, and triggers the workflow.

The `Release` workflow (`.github/workflows/release.yml`) has a `publish-ppa` job that runs on every `vX.Y.Z` tag after the PyPI publish succeeds. It imports the Launchpad signing key, builds and signs the source package with `scripts/build-ppa.sh`, verifies the signature, uploads it with `dput ppa:<LP_LAUNCHPAD_ID>/tools`, and stores the source package as a workflow artifact.

The following repository secrets must exist in `alan-n7x/py-roku-remote` (Settings → Secrets and variables → Actions):

- `GPG_PRIVATE_KEY`: the armored private key registered on Launchpad:
  ```bash
  gpg --armor --export-secret-keys BDF605107B4F372A5EA90549F6AC4CE09D8D8BCE
  ```
- `GPG_PASSPHRASE`: the passphrase of that key.
- `LP_LAUNCHPAD_ID`: `alan-n7x`.

The job uses the GitHub environment `ppa` and verifies that the imported key fingerprint is `BDF605107B4F372A5EA90549F6AC4CE09D8D8BCE`. If you rotate the signing key, update the key on Launchpad, the secrets, and the `EXPECTED_FINGERPRINT` value in the workflow. The release job also checks that the upstream version in `debian/changelog` matches `pyproject.toml` and the tag.

## Manual build and upload (fallback)

On Ubuntu (or a container) install the build tools:

```bash
sudo apt install devscripts debhelper dpkg-dev build-essential dput
```

The Launchpad account `alan-n7x` has its OpenPGP key `BDF605107B4F372A5EA90549F6AC4CE09D8D8BCE` registered. Make sure `debian/changelog` has the new upstream version with a Debian revision (e.g. `0.1.6-1`) and the series `resolute`. Then build a signed source package and upload it:

```bash
scripts/build-ppa.sh BDF605107B4F372A5EA90549F6AC4CE09D8D8BCE
dput ppa:alan-n7x/tools dist-ppa/py-roku-remote_0.1.6-1_source.changes
```

Launchpad builds the `.deb` for the enabled series (a few minutes) and publishes it in the PPA. Do not upload binary `.deb` files; Launchpad builds them from the source package. Use `dput -f` only if you need to force a re-upload of the same version.

## Install for users

```bash
sudo add-apt-repository ppa:alan-n7x/tools
sudo apt update
sudo apt install py-roku-remote
roku-remote
```

## Notes

- The package installs a launcher at `/usr/bin/roku-remote` that uses the system Python 3 and `python3-pyqt6`; it does not create a virtualenv.
- The Debian revision lives in `debian/changelog` (`0.1.6-1`) and is separate from the PyPI version (`0.1.6`). When upstream releases a new version, update both. Launchpad ties `.orig.tar.gz` files to the upstream version, so a packaging fix that changes the upstream tarball needs a new upstream version (e.g. `0.1.6-1`), not only a new Debian revision.
- `scripts/gpg-ci-wrapper.sh` provides non-interactive GPG signing in GitHub Actions using the `GPG_PASSPHRASE` secret; local manual builds keep using the normal pinentry prompt.
- `lintian` reports only non-blocking warnings for a first upload (no manual page, no upstream-changelog name, initial upload closes no bug).
