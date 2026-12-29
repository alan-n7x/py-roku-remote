# Flatpak / Flathub preparation

This directory contains the desktop entry, launcher, and AppStream metadata used by the Flatpak build. The root manifest currently builds these files from this repository so GitHub Actions can produce a review artifact.

## What the build needs

- The app uses the Flathub PyQt BaseApp with the KDE runtime. This supplies PyQt6 and Qt in a form compatible with Flathub's source-build policy.
- `--share=network` is required for SSDP discovery and Roku ECP requests on the local network. This is a broad network permission and must be explained in the Flathub submission.
- The build copies the Python package and Qt Designer file into `/app/share/roku-remote`; the launcher adds that package path and starts the existing app entry point.
- The bundle produced by GitHub Actions is a build artifact for review. Flathub publication itself happens after a submission pull request is reviewed and merged.

## Before submitting to Flathub

1. Review the MIT license in the root `LICENSE` file and confirm the name/year in its copyright line are right.
2. The Flathub application ID is `io.github.alan_n7x.py-roku-remote`: the GitHub user `alan-n7x` becomes `alan_n7x` because Flatpak only allows `-` in the last segment, and the last segment matches the repository name `py-roku-remote` so Flathub derives `https://github.com/alan-n7x/py-roku-remote`.
3. Publish a versioned source release and change the manifest source from local files to a pinned public Git tag/commit. A Flathub submission must build from source fetched by the manifest; it cannot depend on this repository checkout being present in the Flathub submission repository.
4. Review the English store description and app UI localization against Flathub's language requirements. The app currently presents its UI in Brazilian Portuguese.
5. Build and inspect the artifact, then submit only the manifest and required packaging metadata in a pull request to Flathub's `new-pr` branch.

See the Flathub [submission guide](https://docs.flathub.org/docs/for-app-authors/submission) and [requirements](https://docs.flathub.org/docs/for-app-authors/requirements) before opening the pull request.

## Flathub account and submission steps

Flathub submissions use GitHub; there is no paid store account to create. Before submitting, enable two-factor authentication on the GitHub account. The first publication is a pull request against the `new-pr` branch in `flathub/flathub`:

```bash
gh repo fork --clone flathub/flathub
cd flathub
git checkout --track origin/new-pr
git checkout -b add-roku-remote new-pr
```

After the source pin, metadata, and permission explanation are ready, copy the submission files into that branch, commit, push, and open a pull request with base branch `new-pr` and title `Add io.github.alan_n7x.py-roku-remote`. Reviewers handle the initial listing. After approval, Flathub creates the app repository and invites the maintainer; accept the invitation within one week. Routine app updates then go through pull requests in that new repository.
