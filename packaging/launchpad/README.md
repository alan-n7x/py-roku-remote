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

## Build and upload a release

On Ubuntu (or a container) install the build tools:

```bash
sudo apt install devscripts debhelper dpkg-dev build-essential dput
```

The Launchpad account `alan-n7x` already has its OpenPGP key registered (fingerprint `22EE8C9BEC025C3F0ADBC17289CF049935855E1E`). Make sure `debian/changelog` has the new upstream version with a Debian revision (e.g. `0.1.4-1`) and the series `resolute`. Then build a signed source package and upload it:

```bash
scripts/build-ppa.sh 22EE8C9BEC025C3F0ADBC17289CF049935855E1E
dput ppa:alan-n7x/tools dist-ppa/py-roku-remote_0.1.3-1_source.changes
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
- The Debian revision lives in `debian/changelog` (`0.1.3-1`) and is separate from the PyPI version (`0.1.3`). When upstream releases a new version, update both.
- `lintian` reports only non-blocking warnings for a first upload (no manual page, no upstream-changelog name, initial upload closes no bug).
