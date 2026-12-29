#!/usr/bin/env bash
# Prepara uma nova versão do py-roku-remote.
# Uso: scripts/bump-version.sh <versao> [--commit] [--tag] [--push] [--no-test]
set -euo pipefail

PROJECT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)"
cd "$PROJECT_DIR"

exec python3 - "$@" <<'PY'
from __future__ import annotations

import email.utils
import html
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

REPO_URL = "https://github.com/alan-n7x/py-roku-remote"
FILES = [
    "pyproject.toml",
    "uv.lock",
    "debian/changelog",
    "CHANGELOG.md",
    "packaging/flatpak/io.github.alan_n7x.py-roku-remote.metainfo.xml",
]

args = sys.argv[1:]
valid_flags = {"--commit", "--tag", "--push", "--no-test"}
unknown = [a for a in args if a.startswith("--") and a not in valid_flags]
positional = [a for a in args if not a.startswith("--")]
if unknown or len(positional) != 1:
    print("Uso: scripts/bump-version.sh <versao> [--commit] [--tag] [--push] [--no-test]", file=sys.stderr)
    raise SystemExit(2)

new_version = positional[0]
if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", new_version):
    print(f"Versão inválida: {new_version}. Use o formato X.Y.Z (ex.: 0.1.7).", file=sys.stderr)
    raise SystemExit(2)

make_commit = any(f in args for f in ("--commit", "--tag", "--push"))
make_tag = "--tag" in args
make_push = "--push" in args
run_tests = "--no-test" not in args


def run(cmd: list[str], *, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, text=True, check=check)


def git(*cmd: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *cmd], text=True, check=check, capture_output=True)


def fail(message: str) -> None:
    print(f"Erro: {message}", file=sys.stderr)
    raise SystemExit(1)


def version_tuple(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in version.split("."))


def restore_files() -> None:
    subprocess.run(["git", "reset", "-q", "--", *FILES], check=False)
    subprocess.run(["git", "checkout", "--", *FILES], check=False)


# Trabalhar sempre a partir de uma árvore limpa evita misturar mudanças não relacionadas.
if git("status", "--porcelain", "--untracked-files=no", check=False).stdout.strip():
    fail("há alterações não commitadas. Faça commit ou stash antes de trocar a versão.")

pyproject_path = Path("pyproject.toml")
pyproject = pyproject_path.read_text(encoding="utf-8")
match = re.search(r'(?m)^version = "([^"]+)"', pyproject)
if not match:
    fail("não encontrei a versão em pyproject.toml")
current_version = match.group(1)
if version_tuple(new_version) <= version_tuple(current_version):
    fail(f"a nova versão ({new_version}) precisa ser maior que a atual ({current_version}).")

branch = git("rev-parse", "--abbrev-ref", "HEAD", check=False).stdout.strip()
if make_tag and branch != "main":
    fail(f"crie a tag a partir da branch main (branch atual: {branch}).")
if git("rev-parse", "-q", "--verify", f"refs/tags/v{new_version}", check=False).returncode == 0:
    fail(f"a tag v{new_version} já existe.")

# Notas da release a partir dos commits desde a tag anterior.
previous_tag = f"v{current_version}"
if git("rev-parse", "-q", "--verify", f"refs/tags/{previous_tag}", check=False).returncode != 0:
    described = git("describe", "--tags", "--abbrev=0", check=False).stdout.strip()
    if described:
        previous_tag = described
log = git("log", "--no-merges", "--reverse", "--pretty=format:%s", f"{previous_tag}..HEAD", check=False).stdout
subjects = [
    line.strip()
    for line in log.splitlines()
    if line.strip() and not line.strip().lower().startswith("release ")
]
if not subjects:
    subjects = [f"Release {new_version}."]

today = date.today()
today_iso = today.isoformat()
rfc_date = email.utils.formatdate(localtime=True)
modified = False

try:
    # pyproject.toml
    pyproject_path.write_text(
        re.sub(r'(?m)^version = "([^"]+)"', f'version = "{new_version}"', pyproject, count=1),
        encoding="utf-8",
    )
    modified = True

    # debian/changelog
    debian_path = Path("debian/changelog")
    debian = debian_path.read_text(encoding="utf-8")
    first_line = debian.splitlines()[0] if debian.splitlines() else ""
    series_match = re.match(r"^py-roku-remote \([^)]+\) (\S+);", first_line)
    series = series_match.group(1) if series_match else "resolute"
    trailer_match = re.search(r"(?m)^ -- (.+?)  .+$", debian)
    if not trailer_match:
        fail("não encontrei o trailer Maintainer em debian/changelog")
    maintainer = trailer_match.group(1)
    entry = (
        f"py-roku-remote ({new_version}-1) {series}; urgency=medium\n\n"
        f"  * New upstream release {new_version}.\n\n"
        f" -- {maintainer}  {rfc_date}\n\n"
    )
    debian_path.write_text(entry + debian, encoding="utf-8")

    # CHANGELOG.md
    changelog_path = Path("CHANGELOG.md")
    changelog = changelog_path.read_text(encoding="utf-8")
    if re.search(r"(?m)^## \[Não lançado\][ \t]*$", changelog):
        changelog = re.sub(
            r"(?m)^## \[Não lançado\][ \t]*$",
            f"## [{new_version}] - {today_iso}",
            changelog,
            count=1,
        )
    else:
        bullets = "\n".join(f"- {subject}" for subject in subjects)
        section = f"## [{new_version}] - {today_iso}\n\n### Alterado\n\n{bullets}\n\n"
        heading_match = re.search(r"(?m)^## \[[0-9]", changelog)
        if heading_match:
            changelog = changelog[: heading_match.start()] + section + changelog[heading_match.start():]
        else:
            changelog = changelog.rstrip() + "\n\n" + section
    link_line = f"[{new_version}]: {REPO_URL}/releases/tag/v{new_version}"
    if link_line not in changelog:
        link_match = re.search(r"(?m)^\[[0-9][^\]]*\]: ", changelog)
        if link_match:
            changelog = changelog[: link_match.start()] + link_line + "\n" + changelog[link_match.start():]
        else:
            changelog = changelog.rstrip() + "\n\n" + link_line + "\n"
    changelog_path.write_text(changelog, encoding="utf-8")

    # metainfo AppStream
    metainfo_path = Path("packaging/flatpak/io.github.alan_n7x.py-roku-remote.metainfo.xml")
    metainfo = metainfo_path.read_text(encoding="utf-8")
    if f'<release version="{new_version}"' in metainfo:
        fail(f"já existe uma entrada para a versão {new_version} no metainfo")
    escaped = [html.escape(subject, quote=False) for subject in subjects]
    if escaped:
        description = (
            "        <p>Changes in this release:</p>\n"
            "        <ul>\n"
            + "\n".join(f"          <li>{item}</li>" for item in escaped)
            + "\n        </ul>"
        )
    else:
        description = f"        <p>Version {new_version}.</p>"
    release_block = (
        f'    <release version="{new_version}" date="{today_iso}">\n'
        f'      <url type="details">{REPO_URL}/releases/tag/v{new_version}</url>\n'
        f"      <description>\n{description}\n      </description>\n"
        f"    </release>\n"
    )
    if "  <releases>\n" not in metainfo:
        fail("não encontrei o bloco <releases> no metainfo")
    metainfo_path.write_text(
        metainfo.replace("  <releases>\n", "  <releases>\n" + release_block, 1),
        encoding="utf-8",
    )

    # uv.lock e verificações
    run(["uv", "lock"])
    deb_version_match = re.match(r"^py-roku-remote \(([^)]+)\)", debian_path.read_text(encoding="utf-8").splitlines()[0])
    deb_upstream = deb_version_match.group(1).rsplit("-", 1)[0] if deb_version_match else ""
    if deb_upstream != new_version:
        fail("a versão do debian/changelog não ficou alinhada com pyproject.toml")
    if run_tests:
        run(["uv", "run", "ruff", "check", "."])
        run(["uv", "run", "pytest", "-q"])

    print(f"Versão {current_version} -> {new_version} preparada em: {', '.join(FILES)}")

    if not make_commit:
        print("\nRevise com 'git diff' e finalize com:")
        print(f'  git add {" ".join(FILES)} && git commit -m "Release {new_version}"')
        print(f'  git tag -a v{new_version} -m "py-roku-remote {new_version}"')
        print(f"  git push && git push origin v{new_version}")
    else:
        git("add", *FILES)
        git("commit", "-m", f"Release {new_version}")
        print(f'Commit criado: Release {new_version}')
        if make_tag:
            git("tag", "-a", f"v{new_version}", "-m", f"py-roku-remote {new_version}")
            print(f"Tag criada: v{new_version}")
        if make_push:
            if branch == "main":
                git("push")
            else:
                git("push", "-u", "origin", branch)
            print(f"Branch {branch} enviada para o origin.")
            if make_tag:
                git("push", "origin", f"v{new_version}")
                print(f"Tag v{new_version} enviada: o workflow Release vai publicar no PyPI, GitHub e PPA.")
        else:
            print("\nPróximos passos:")
            if branch == "main":
                print("  git push")
            else:
                print(f"  git push -u origin {branch}")
            if not make_tag:
                print(f'  git tag -a v{new_version} -m "py-roku-remote {new_version}" && git push origin v{new_version}')
            else:
                print(f"  git push origin v{new_version}")
except BaseException as exc:
    if isinstance(exc, subprocess.CalledProcessError) and exc.stderr:
        print(exc.stderr.strip(), file=sys.stderr)
    last_subject = ""
    if Path(".git").exists():
        last_subject = git("log", "-1", "--pretty=%s", check=False).stdout.strip()
    if last_subject != f"Release {new_version}":
        restore_files()
    raise
PY
