# Flatpak / Flathub

This directory contains the files used by the Flatpak build:

- `roku-remote`: launcher installed as `/app/bin/roku-remote`.
- `roku-remote.desktop`: desktop entry installed as `io.github.alan_n7x.py-roku-remote.desktop`.
- `io.github.alan_n7x.py-roku-remote.metainfo.xml`: AppStream metadata, including description, screenshots, releases and brand colours.
- `io.github.alan_n7x.py-roku-remote.yml`: manifest for the Flathub submission, pinned to a published release tag.

The manifest at the repository root builds the same files from the local checkout and is used by the `Flatpak build` GitHub Actions workflow to validate changes before a release. The manifest in this directory is the one copied to the root of the `flathub/flathub` submission branch.

## Build requirements and permissions

- The app uses `org.kde.Platform` / `org.kde.Sdk` 6.11 with the Flathub `com.riverbankcomputing.PyQt.BaseApp` 6.11, which provides PyQt6 and Qt in a form compatible with Flathub's source-build policy. PyQt BaseApp 6.12 was not available yet when the manifest was pinned; the linter warning about runtime 6.12 can be revisited once it is published.
- `--share=network` is required for SSDP discovery and Roku ECP requests on the local network. This is a broad network permission and must be explained in the Flathub submission pull request.
- `--share=ipc`, `--socket=wayland` and `--socket=fallback-x11` are the standard desktop permissions for a Qt application.
- The build installs the Python package and its resources under `/app/share/roku-remote/src/roku_remote`; the launcher adds that path to `PYTHONPATH` and starts the app.

## Validation

The Flathub container used by GitHub Actions includes `flatpak-builder-lint`:

```bash
flatpak-builder-lint manifest packaging/flatpak/io.github.alan_n7x.py-roku-remote.yml
flatpak-builder-lint appstream packaging/flatpak/io.github.alan_n7x.py-roku-remote.metainfo.xml
```

Building the submission manifest locally downloads the source from the pinned tag:

```bash
flatpak-builder --repo=repo --disable-rofiles-fuse --install-deps-from=flathub \
  --force-clean --default-branch=master --arch=x86_64 flatpak_app \
  packaging/flatpak/io.github.alan_n7x.py-roku-remote.yml
flatpak-builder-lint repo repo
```

## Submission pull request

Flathub submissions use GitHub; there is no separate store account. Enable two-factor authentication on the GitHub account and log in at <https://flathub.org> with GitHub (the Flathub developer portal uses the same account).

1. Fork <https://github.com/flathub/flathub> without checking "Copy the master branch only".
2. Clone the fork and work on the `new-pr` branch:
   ```bash
   git clone --branch=new-pr https://github.com/<user>/flathub.git
   cd flathub
   git checkout -b add-py-roku-remote new-pr
   ```
3. Copy `packaging/flatpak/io.github.alan_n7x.py-roku-remote.yml` from this repository to the root of the fork.
4. Commit, push and open a pull request **against the `new-pr` branch** (not `master`) titled `Add io.github.alan_n7x.py-roku-remote`.
5. In the PR description, explain the network permission: the app discovers Roku devices via SSDP and sends ECP commands to the TV on the local network.

Reviewers are volunteers and may ask for changes. Once approved, Flathub creates the `flathub/io.github.alan_n7x.py-roku-remote` repository and invites the maintainer; accept the invitation within one week. Routine updates are then pull requests in that repository that bump the source tag and commit in the manifest.

Relevant references: [submission guide](https://docs.flathub.org/docs/for-app-authors/submission), [requirements](https://docs.flathub.org/docs/for-app-authors/requirements), [MetaInfo guidelines](https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines) and [linter documentation](https://docs.flathub.org/docs/for-app-authors/linter).
