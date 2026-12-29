# Changelog

Todas as mudanças relevantes deste projeto são documentadas neste arquivo.

O formato segue [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/) e o
versionamento segue [Semantic Versioning](https://semver.org/lang/pt-BR/).

## [Não lançado]

### Adicionado

- Script `scripts/bump-version.sh` para automatizar a troca de versão em `pyproject.toml`, `uv.lock`, `debian/changelog`, `CHANGELOG.md` e no metainfo, com opções de commit, tag e push e geração automática das notas a partir dos commits.

## [0.1.6] - 2026-12-29

### Corrigido

- Assinatura do pacote fonte no workflow de release força o backend GPG do `dpkg-buildpackage` (`--sign-backend=gpg`), evitando a falha com o backend Sequoia (`sq`) nos runners do GitHub Actions.

## [0.1.5] - 2026-12-29

### Adicionado

- Job `publish-ppa` no workflow `Release`: em cada tag `vX.Y.Z`, após o PyPI, assina e envia o pacote fonte automaticamente para `ppa:alan-n7x/tools` no Launchpad usando os secrets `GPG_PRIVATE_KEY`, `GPG_PASSPHRASE` e `LP_LAUNCHPAD_ID`.
- `scripts/gpg-ci-wrapper.sh` para assinatura GPG não interativa no CI.
- Verificação de consistência entre `pyproject.toml` e `debian/changelog` no CI e no workflow de release.

## [0.1.4] - 2026-12-29

### Adicionado

- Empacotamento Debian/Ubuntu em `debian/`, script `scripts/build-ppa.sh` e documentação em `packaging/launchpad/README.md`.
- Seção de instalação via PPA no README (`ppa:alan-n7x/tools`).

### Alterado

- Removidos o manifest e as instruções de submissão ao Flathub; o Flatpak continua disponível apenas como bundle local.

## [0.1.3] - 2026-12-29

### Adicionado

- Aviso explícito no AppStream e no README de que o aplicativo é não oficial e não é afiliado, endossado ou patrocinado pela Roku, Inc.

### Alterado

- Metadados de release atualizados para 0.1.3 e manifest do Flathub apontando para a nova tag.

## [0.1.2] - 2026-12-29

### Adicionado

- Screenshot do aplicativo em `assets/screenshots/main-window.png`, usada no AppStream.
- Metadados AppStream para Flathub: `<releases>`, `<screenshots>`, `<developer>`, `<branding>` e URL do código-fonte.
- Palavras-chave no desktop entry.

### Alterado

- Versão atualizada para 0.1.2 e pacote preparado para submissão ao Flathub.

## [0.1.1] - 2026-12-28

### Adicionado

- Empacotamento como pacote Python instalável via PyPI (`py-roku-remote`, comando `roku-remote`), com wheel e sdist.
- Workflow de CI (lint com ruff, testes em Python 3.10, 3.12 e 3.14 e smoke test do wheel).
- Workflow de release por tag `vX.Y.Z` com publicação via PyPI Trusted Publishing e GitHub Release.
- Testes dos recursos do pacote, da janela principal e do cliente ECP.
- Metadados do pacote: autores, URLs, palavras-chave, classificadores e grupo de dependências de desenvolvimento.

### Alterado

- `untitled.ui` e o ícone foram movidos para `src/roku_remote/resources/` e passam a ser carregados com `importlib.resources`, permitindo executar o app fora do checkout do repositório.
- Manifest Flatpak, workflow do Flatpak, `scripts/install.sh` e README atualizados para os novos caminhos dos recursos.
- ID Flatpak alterado para `io.github.alan_n7x.py-roku-remote`, válido para o Flatpak (hífen só é permitido no último segmento) e alinhado ao repositório `alan-n7x/py-roku-remote`.
- Código ajustado às regras do ruff (imports, exceções e expressões regulares).

## [0.1.0] - 2026-12-11

### Adicionado

- Controle de Roku TV pela rede local usando a API ECP.
- Interface gráfica em PyQt6.
- Descoberta de aparelhos por SSDP e conexão manual por IP.
- Identificação e salvamento local de TVs lembradas.
- Licença MIT.
- Preparação de empacotamento Flatpak e workflow para validar o build no GitHub Actions.

[0.1.6]: https://github.com/alan-n7x/py-roku-remote/releases/tag/v0.1.6
[0.1.5]: https://github.com/alan-n7x/py-roku-remote/releases/tag/v0.1.5
[0.1.4]: https://github.com/alan-n7x/py-roku-remote/releases/tag/v0.1.4
[0.1.3]: https://github.com/alan-n7x/py-roku-remote/releases/tag/v0.1.3
[0.1.2]: https://github.com/alan-n7x/py-roku-remote/releases/tag/v0.1.2
[0.1.1]: https://github.com/alan-n7x/py-roku-remote/releases/tag/v0.1.1
[0.1.0]: https://github.com/alan-n7x/py-roku-remote/releases/tag/v0.1.0
