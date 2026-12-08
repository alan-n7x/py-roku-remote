# Roku Remote

Controle Roku multiplataforma em Python, PyQt6 e `uv`.

## Requisitos

- Python 3.10 ou superior
- `uv`
- Roku e computador na mesma rede local
- No Roku OS 14.1 ou posterior, habilite **Control by mobile apps** para aceitar comandos de controle

## Preparar e executar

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
- Verificação da conexão consultando `query/device-info`
- Exibição do nome, modelo, número de série e IP do aparelho conectado
- Navegação, Home, Voltar, controles de mídia e volume via ECP
- Operações de rede em threads de trabalho para manter a janela responsiva

O arquivo `untitled.ui` continua editável pelo Qt Designer. O cliente de protocolo fica em `src/roku_remote/roku_client.py`.
O ícone do aplicativo está em `assets/roku-remote.png` e é instalado no tema local de ícones pelo script.

## Dependência

As dependências são declaradas em `pyproject.toml`. Execute `uv sync` com acesso ao PyPI na primeira instalação; depois o ambiente local pode ser reutilizado pelo `uv`.
