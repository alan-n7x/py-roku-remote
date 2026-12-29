# Flatpak bundle (local build)

This directory contains the files used to build a local Flatpak bundle:

- `roku-remote`: launcher installed as `/app/bin/roku-remote`.
- `roku-remote.desktop`: desktop entry installed as `io.github.alan_n7x.py-roku-remote.desktop`.
- `io.github.alan_n7x.py-roku-remote.metainfo.xml`: AppStream metadata.

The app is **not published on Flathub**. The manifest at the repository root builds from the local checkout and the `Flatpak build` GitHub Actions workflow produces `roku-remote.flatpak` as a build artifact that can be installed manually:

```bash
git clone https://github.com/alan-n7x/py-roku-remote.git
cd py-roku-remote
flatpak-builder --repo=repo --disable-rofiles-fuse --install-deps-from=flathub \
  --force-clean --default-branch=master --arch=x86_64 flatpak_app \
  io.github.alan_n7x.py-roku-remote.yml
flatpak build-bundle repo roku-remote.flatpak io.github.alan_n7x.py-roku-remote
flatpak install --user ./roku-remote.flatpak
```

The app uses `org.kde.Platform` / `org.kde.Sdk` 6.11 with the `com.riverbankcomputing.PyQt.BaseApp` 6.11, which supplies PyQt6 and Qt. `--share=network` is required for SSDP discovery and Roku ECP requests on the local network. The build installs the Python package and its resources under `/app/share/roku-remote/src/roku_remote`; the launcher adds that path to `PYTHONPATH` and starts the app.
