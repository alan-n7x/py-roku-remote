# Comandos e funções Roku (ECP)

Referência inicial para planejar um controle Roku em Python/PyQt. A API oficial é o **External Control Protocol (ECP)**: uma interface HTTP na rede local, normalmente na porta `8060`. Os comandos disponíveis variam conforme o modelo, a versão do Roku OS e as configurações do aparelho.

> “Todos os possíveis” não forma uma lista fechada: além das teclas documentadas, o ECP aceita sequências arbitrárias de teclas e caracteres literais. As combinações são, portanto, montadas conforme a tarefa. Este documento enumera os comandos e valores documentados pela Roku e marca os recursos específicos ou restritos.

## Requisitos e conexão

| Item | Detalhe |
|---|---|
| Rede | Computador e Roku precisam estar acessíveis na mesma rede local. |
| Porta/protocolo | HTTP na porta `8060`; exemplo: `http://IP_DO_ROKU:8060/`. |
| Descoberta | SSDP, multicast `239.255.255.250:1900`, tipo de serviço `roku:ecp`. A resposta fornece o endereço ECP no cabeçalho `Location`. |
| Controle de teclas | No Roku OS 14.1 ou posterior, habilitar **Configurações → Sistema → Configurações avançadas do sistema → Control by mobile apps → Enabled**. O nome pode variar conforme idioma/modelo. |
| Compatibilidade | Teclas de volume, energia, entradas, canais e funções de depuração dependem do aparelho. Roku player externo não oferece necessariamente as funções de uma Roku TV. |

## Teclas do controle

Enviar como `POST http://IP_DO_ROKU:8060/keypress/<TECLA>` sem corpo. Para segurar uma tecla, usar `POST /keydown/<TECLA>` e depois `POST /keyup/<TECLA>`.

| Grupo | Valor ECP | Uso |
|---|---|---|
| Navegação | `Up`, `Down`, `Left`, `Right` | Navegar pela interface |
| Seleção | `Select` | Confirmar item selecionado |
| Navegação | `Home`, `Back` | Início e voltar |
| Reprodução | `Play`, `Rev`, `Fwd`, `InstantReplay` | Reproduzir/pausar conforme contexto, retroceder, avançar e replay instantâneo |
| Informação | `Info` | Informações da interface/conteúdo, quando suportado |
| Busca/voz | `Search` | Tecla documentada para abrir/segurar a interface de voz; disponibilidade depende do aparelho. Não confundir com o antigo endpoint `/search`. |
| Teclado na tela | `Enter`, `Backspace` | Confirmar entrada de texto e apagar |
| Localizador do controle | `FindRemote` | Acionar o localizador em aparelhos compatíveis; `query/device-info` inclui `supports-find-remote` |
| Volume (Roku TV/aparelhos compatíveis) | `VolumeUp`, `VolumeDown`, `VolumeMute` | Aumentar, diminuir e silenciar |
| Energia (Roku TV/aparelhos compatíveis) | `PowerOff` | Desligar a TV |
| Sintonizador (Roku TV) | `ChannelUp`, `ChannelDown` | Trocar canal quando estiver assistindo ao sintonizador de TV |
| Entradas (Roku TV) | `InputTuner`, `InputHDMI1`, `InputHDMI2`, `InputHDMI3`, `InputHDMI4`, `InputAV1` | Selecionar entrada disponível no modelo |

### Digitação

Quando houver um teclado na tela, envie caracteres com o prefixo `Lit_`:

| Exemplo | Significado |
|---|---|
| `Lit_a` | Digitar `a` |
| `Lit_7` | Digitar `7` |
| `Lit_%C3%A7` | Digitar `ç` (caractere UTF-8 codificado para URL) |
| `Enter` | Concluir/confirmar o campo de texto |
| `Backspace` | Apagar caractere |

Envie cada caractere como uma tecla separada. Codifique corretamente os caracteres para URL.

## Endpoints ECP documentados

| Endpoint | Método | O que faz | Requisitos/observações |
|---|---|---|---|
| `/query/device-info` | GET | Informações do aparelho: modelo, número de série, versão de software e capacidades | Consulta geral; OS 15.0 acrescenta indicadores de suporte a controle de energia/áudio em players compatíveis |
| `/query/media-player` | GET | Estado do player, posição/duração, segmento, formato de áudio e buffering | Campos dependem do conteúdo/aparelho |
| `/query/apps` | GET | Lista canais/apps instalados e seus IDs | O endpoint é usado por ECP; pode ser bloqueado conforme aparelho/configuração |
| `/query/active-app` | GET | App em primeiro plano | Útil para atualizar o estado do controle |
| `/query/icon/<APP_ID>` | GET | Ícone binário de um app | Requer “Control by mobile apps” habilitado no OS 14.1+ |
| `/query/audio-device` | GET | Volume e mute globais e por destino de áudio | Disponível desde Roku OS 15.3; requer “Control by mobile apps” |
| `/query/tv-channels` | GET | Lista canais do sintonizador da Roku TV | Requer “Control by mobile apps”; somente modelos aplicáveis |
| `/query/tv-active-channel` | GET | Canal atual e metadados/sinal disponíveis | Requer “Control by mobile apps”; somente modelos aplicáveis |
| `/launch/<APP_ID>` | POST | Abre um app instalado | O ID pode ser obtido pela lista de apps, quando disponível |
| `/launch/<APP_ID>?contentID=<ID>&mediaType=<TIPO>` | POST | Abre app em conteúdo específico (deep link) | O app precisa implementar deep linking; parâmetros são definidos pelo app |
| `/keypress/<TECLA>` | POST | Pressiona e solta uma tecla | Requer “Control by mobile apps” |
| `/keydown/<TECLA>` | POST | Pressiona e mantém uma tecla | Requer “Control by mobile apps”; combinar com `keyup` |
| `/keyup/<TECLA>` | POST | Solta uma tecla | Requer “Control by mobile apps” |
| `/input?<parametros>` | POST | Envia parâmetros/eventos à aplicação Roku em primeiro plano | Voltado a apps que implementam o protocolo; parâmetros devem ser URL-encoded |

### Comandos de diagnóstico/desenvolvimento

Estes não são funções normais de um controle remoto. Em geral exigem **Developer Mode** e **Control by mobile apps = Enabled**. Acesso e resultados variam conforme o aparelho e o app.

| Endpoint | O que faz |
|---|---|
| `/query/chanperf[/<APP_ID>]?duration-seconds=<N>` | CPU e memória do app em primeiro plano ou de um app indicado |
| `/query/r2d2-bitmaps` | Bitmaps e uso de memória de textura |
| `/query/sgnodes/all` | Nós SceneGraph do app em execução |
| `/query/sgnodes/roots` | Nós raiz sem pai |
| `/query/sgnodes/nodes?node-id=<ID>` | Nós com determinado identificador |
| `/query/sgrendezvous/track[/<APP_ID>]` | Inicia registro de eventos rendezvous |
| `/query/sgrendezvous` | Lê eventos registrados |
| `/query/sgrendezvous/untrack` | Para o registro |
| `/query/registry/<APP_ID>` | Lê dados de registry do app |
| `/query/graphics-frame-rate` | Consulta taxa recente de quadros gráficos |
| `/fwbeacons/track[/<APP_ID>]` | Inicia rastreamento de eventos do ciclo de vida do app/mídia |
| `/query/fwbeacons` | Lê eventos rastreados |
| `/fwbeacons/untrack` | Para rastreamento e descarta eventos em fila |
| `/query/app-object-counts/<APP_ID>` | Contagem de objetos BrightScript do app |
| `/query/app-state/<APP_ID>` | Estado do app: ativo, em segundo plano ou inativo |
| `/exit-app/<APP_ID>` | Suspende ou encerra um app em execução |
| `/exit-app/<APP_ID>/true` | Força encerramento mesmo para app com Instant Resume |

## Combinações e sequências

Não existe um catálogo universal de “combinações”: o cliente pode enviar qualquer sequência de teclas reconhecidas. Uma combinação é uma série ordenada de requisições. O resultado depende da tela atual e do app aberto.

| Objetivo | Sequência ilustrativa |
|---|---|
| Voltar ao início | `Home` |
| Navegar e selecionar | `Up` / `Down` / `Left` / `Right` → `Select` |
| Abrir um app pelo menu | `Home` → direções até o app → `Select` |
| Digitar uma busca | `Lit_<caractere>` para cada caractere → `Enter` |
| Avançar por vários itens | Repetir `Right` (ou outra direção) e então `Select` |
| Segurar uma direção | `keydown/Right` → aguardar → `keyup/Right` |
| Abrir entrada HDMI | `InputHDMI1` (ou outra entrada suportada) |
| Ajustar volume | Repetir `VolumeUp` ou `VolumeDown`; `VolumeMute` alterna mute |

Para uma sequência longa, o cliente deve inserir uma pequena pausa entre teclas e permitir cancelamento. Não assumir que duas teclas simultâneas funcionam como combinação física: ECP documenta comandos individuais e pressionamento/soltura, mas o comportamento simultâneo pode não ser suportado.

## Exemplos HTTP

```bash
# Ir para Home
curl -X POST -d '' http://192.168.1.50:8060/keypress/Home

# Consultar o aparelho
curl http://192.168.1.50:8060/query/device-info

# Segurar Right por um instante e soltar
curl -X POST -d '' http://192.168.1.50:8060/keydown/Right
sleep 1
curl -X POST -d '' http://192.168.1.50:8060/keyup/Right

# Abrir um app (substitua pelo ID correto)
curl -X POST -d '' http://192.168.1.50:8060/launch/12
```

## Limites e observações

- O antigo endpoint `/search` foi descontinuado a partir do Roku OS 12.0. Busca digitada no teclado da tela usa `Lit_...`; `Search` é uma tecla de controle diferente.
- Desde o Roku OS 14.1, comandos de tecla, ícone e algumas consultas de TV/áudio dependem da permissão **Control by mobile apps**. Uma consulta de informações pode funcionar enquanto o controle de teclas é recusado.
- A Roku documenta restrições à emissão de ECP por aplicativos de terceiros e descontinuou comandos ECP originados de dentro de canais Roku. Antes de distribuir um controle, confira a política vigente e teste nos modelos-alvo.
- ECP é controle por rede local; não exponha a porta do Roku à internet.
- Os nomes de apps, IDs, deep links, entradas e recursos variam. Não presumir que todos os modelos tenham botões ou serviços idênticos.

## Referências oficiais

- [Roku Developer: External Control Protocol (ECP)](https://developer.roku.com/dev/docs/external-control-api) — descoberta SSDP, endpoints, teclas, deep linking e requisitos por versão.
- [Roku Developer: Deep Linking](https://developer.roku.com/dev/docs/deep-linking) — parâmetros que os apps podem aceitar ao serem iniciados.

Documento de planejamento criado em 2026-12-08. Consulte a documentação oficial para conferir mudanças futuras.
