# Roku Remote

Controle Roku multiplataforma em Python, PyQt6 e `uv`.

> Aplicativo não oficial, sem vínculo, endosso ou patrocínio da Roku, Inc. Roku é uma marca registrada da Roku, Inc.

## Requisitos

- Python 3.10 ou superior
- `uv`
- Roku e computador na mesma rede local
- No Roku OS 14.1 ou posterior, habilite **Control by mobile apps** para aceitar comandos de controle

## Instalação via PyPI

Instale o aplicativo de forma isolada com `uv` ou `pipx`:

```bash
uv tool install py-roku-remote
roku-remote
```

```bash
pipx install py-roku-remote
roku-remote
```

O pacote se chama `py-roku-remote` no PyPI e fornece o comando `roku-remote`.

## Instalação no Ubuntu (PPA)

Para Ubuntu 26.04 (resolute), o pacote está na PPA `ppa:alan-n7x/tools`:

```bash
sudo add-apt-repository ppa:alan-n7x/tools
sudo apt update
sudo apt install py-roku-remote
roku-remote
```

O pacote usa o Python e o PyQt6 do sistema (`python3-pyqt6` e `pyqt6-dev-tools`) e instala o comando, o atalho e o ícone no menu. Detalhes de build e publicação ficam em [`packaging/launchpad/README.md`](packaging/launchpad/README.md).

## Preparar e executar a partir do código-fonte

```bash
uv sync
uv run roku-remote
```

No CachyOS, instale o atalho no menu de aplicativos com:

```bash
bash scripts/install.sh
```

O script prepara as dependências com `uv`, instala o ícone do projeto e cria o atalho apontando para este checkout. Depois, procure por **Controle Roku** no menu do ambiente gráfico. Para remover o atalho e o ícone:

```bash
bash scripts/uninstall.sh
```

O desinstalador remove somente o atalho; o ambiente virtual e os arquivos do projeto são mantidos.

No Windows, os mesmos comandos funcionam no PowerShell com `uv` instalado. O protocolo e a descoberta usam bibliotecas padrão do Python; o PyQt6 fornece a interface multiplataforma.

## MVP atual

- Descoberta de aparelhos por SSDP
- Conexão manual por endereço IP
- Lista de aparelhos Roku descobertos e lembrados, identificados pelo número de série quando disponível
- Opção **Lembrar esta TV** para guardar nome, modelo, apelido e último IP somente neste computador
- Verificação da conexão consultando `query/device-info`
- Exibição do nome, modelo, número de série e IP do aparelho conectado
- Navegação, Home, Voltar, opções (`*`), energia, controles de mídia e volume via ECP
- Operações de rede em threads de trabalho para manter a janela responsiva

O arquivo `src/roku_remote/resources/mainwindow.ui` continua editável pelo Qt Designer. O cliente de protocolo fica em `src/roku_remote/roku_client.py`.
O ícone do aplicativo está em `src/roku_remote/resources/roku-remote.png` e é instalado no tema local de ícones pelo script. A interface e o ícone são carregados do pacote via `importlib.resources`, então funcionam também quando instalados fora do checkout.

### Aparelhos lembrados

Marque **Lembrar esta TV** antes de conectar para manter o aparelho na lista entre execuções. O campo de apelido é opcional; sem ele, a interface usa o nome informado pela própria TV. Desmarcar a opção enquanto uma TV salva está selecionada remove esse registro local.

Os dados ficam em `devices.json` na pasta de configuração do usuário fornecida pelo Qt (`QStandardPaths.AppConfigLocation`), sem sincronização ou envio para serviços externos. O arquivo guarda apenas identificadores e dados necessários para reconhecer e reconectar à TV: número de série, identificador SSDP, nome, modelo, apelido e último IP. O endereço IP pode mudar; uma nova busca atualiza o endereço do aparelho reconhecido. O MAC não é coletado nem salvo.

O botão `*` envia a tecla `Info` do ECP. O botão de energia consulta `power-mode` e envia `powerOff` ou `powerOn` quando o aparelho informa esse estado. Se o modelo não informar `power-mode`, envia `powerOn` para acordá-lo. O despertar depende de a TV manter a conexão de rede disponível em standby.

## Desenvolvimento e releases

```bash
uv sync
uv run ruff check .
uv run pytest
uv build
```

O workflow `CI` roda lint, testes (Python 3.10, 3.12 e 3.14) e um teste de instalação do wheel em ambiente limpo a cada push na `main` e pull request.

O workflow `Release` é disparado por tags `vX.Y.Z`. Para preparar uma versão, use o script de bump — ele atualiza `pyproject.toml`, `uv.lock`, `debian/changelog`, `CHANGELOG.md` (com as notas geradas dos commits desde a tag anterior) e o `<releases>` do metainfo, além de rodar `ruff` e `pytest`:

```bash
scripts/bump-version.sh 0.1.7
```

Revise o `git diff` (ajuste as notas em `CHANGELOG.md` e no metainfo se quiser) e finalize. Para fazer tudo de uma vez — commit, tag e push da branch e da tag — use:

```bash
scripts/bump-version.sh 0.1.7 --commit --tag --push
```

As opções são `--commit`, `--tag`, `--push` e `--no-test`; o script exige a árvore git limpa, recusa versão menor/igual e não deixa a tag ser criada fora da `main`.

A tag precisa corresponder exatamente à versão do `pyproject.toml` e à versão upstream do `debian/changelog`; CI e workflow de release conferem isso antes de gerar `sdist` e wheel, publicar no PyPI via **Trusted Publishing** (OIDC, sem token), criar a GitHub Release com os artefatos anexados e enviar o pacote fonte assinado para a PPA `ppa:alan-n7x/tools` no Launchpad. A publicação no PyPI exige o *pending publisher* do projeto `py-roku-remote` configurado em <https://pypi.org/manage/account/publishing/> (owner `alan-n7x`, repositório `py-roku-remote`, workflow `release.yml`, environment `pypi`); a PPA usa os secrets `GPG_PRIVATE_KEY`, `GPG_PASSPHRASE` e `LP_LAUNCHPAD_ID` configurados neste repositório (veja [`packaging/launchpad/README.md`](packaging/launchpad/README.md)).

## Flatpak (bundle local)

O workflow `Flatpak build` gera um bundle `roku-remote.flatpak` como artefato do GitHub Actions, usando o runtime KDE e a PyQt BaseApp. O aplicativo **não é publicado no Flathub**; o bundle pode ser instalado manualmente com `flatpak install --user ./roku-remote.flatpak`. Veja os comandos e detalhes em [`packaging/flatpak/README.md`](packaging/flatpak/README.md).

## Licença

O código deste projeto está sob a licença MIT. Consulte [LICENSE](LICENSE).

## Dependência

As dependências são declaradas em `pyproject.toml`. Execute `uv sync` com acesso ao PyPI na primeira instalação; depois o ambiente local pode ser reutilizado pelo `uv`.
