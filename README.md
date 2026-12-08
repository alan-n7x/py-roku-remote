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

No Windows, os mesmos comandos funcionam no PowerShell com `uv` instalado. O protocolo e a descoberta usam bibliotecas padrão do Python; o PyQt6 fornece a interface multiplataforma.

## MVP atual

- Descoberta de aparelhos por SSDP
- Conexão manual por endereço IP
- Verificação da conexão consultando `query/device-info`
- Navegação, Home, Voltar, controles de mídia e volume via ECP
- Operações de rede em threads de trabalho para manter a janela responsiva

O arquivo `untitled.ui` continua editável pelo Qt Designer. O cliente de protocolo fica em `src/roku_remote/roku_client.py`.

## Dependência

As dependências são declaradas em `pyproject.toml`. Execute `uv sync` com acesso ao PyPI na primeira instalação; depois o ambiente local pode ser reutilizado pelo `uv`.
