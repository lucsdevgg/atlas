# ATLAS

<p><img src="assets/logo.svg" alt="Logo do ATLAS" width="72" height="72"></p>

[English](README.md)

<a href="https://atlas-lg.vercel.app/">
  <img src="assets/social-preview.png" alt="ATLAS — um guia de conhecimento para agentes de IA" width="100%">
</a>

Uma camada local de orientação para agentes de IA: um pacote de conhecimento
portátil mais um site estático que o explica.

O ATLAS **não** é um chatbot, não é um modelo e não é um serviço. É um
conjunto de arquivos Markdown, uma CLI Python e um servidor MCP local
opcional que ajudam um agente a decidir o que consultar, em quem confiar e
como verificar o próprio trabalho, mais um catálogo de skills auditadas que
a CLI instala de verdade: `atlas install --recommended` baixa o conjunto
principal (impeccable, ui-ux-pro-max, superpowers, ponytail,
n8n-agent-skills) no pinned_ref exato auditado de cada ficha, nunca no HEAD
mais recente. O agente que você já usa continua no controle.

**Veja:** https://atlas-lg.vercel.app (ou abra `index.html` direto).
**Como funciona:** [HOW-IT-WORKS.md](HOW-IT-WORKS.md) — o mecanismo e seus
pontos fracos.
**Aponte um agente para cá:** copie a frase de [`BOOTSTRAP.md`](BOOTSTRAP.md)
— uma entrada única (`AGENTS.md`) para Claude Code, Codex, Gemini, harness
próprio ou agente web via [`llms.txt`](llms.txt). A busca entende português:
`python3 agent-pack/bin/atlas.py search "verificação"`.
**Baixe o pacote:** archive do repositório no GitHub (Code → Download ZIP),
clone (o pacote é a pasta `agent-pack/`) ou use o pacote npm —
`npx -p atlas-agent-pack atlas version` ou `npm install -g atlas-agent-pack`. Sem
conta, sem build.

## O que tem aqui

| Caminho | O que é |
|---|---|
| `site/index.template.html` | A fonte do site: marcação, CSS e script. |
| `index.html` | Gerado do template mais os dados do pacote por `scripts/build_site.py`. Não edite. |
| `read/` | Páginas legíveis para humanos geradas dos documentos Markdown. Não edite; o build regenera. |
| `assets/social-preview.png` | Card de preview de link, 1200×630. |
| `agent-pack/` | A fonte normativa da verdade: orientação, protocolos, catálogo e runtime. |
| `AGENTS.md` / `BOOTSTRAP.md` / `llms.txt` | A entrada única: bootstrap, frase pronta por host e índice para máquinas. |
| `CHANGELOG.md` / `COMPATIBILITY.md` | Histórico de versões; status datado por host (DEMO até existir teste reproduzível registrado). |
| `scripts/` | Verificação. Ver [Verificando](#verificando). |
| `package.json` / `bin/` | Empacotamento npm do `atlas-agent-pack`: o manifest e wrappers Node finos em volta da CLI/MCP Python. |
| `docs/archive/` | Documentos históricos e o catálogo pt-BR anterior (`docs/archive/legacy/`). Guardados por proveniência, não são regras atuais. |

## Usando o pacote

> **Atenção, o caminho npm também precisa de Python.** O pacote npm é um
> wrapper Node fino em volta da CLI Python embutida, então o `npx` só
> funciona com Node 18+ **e** Python 3.8+ no PATH. No Windows, onde
> `python3` costuma não existir, aponte o `ATLAS_PYTHON` pro seu
> interpretador antes (por exemplo `set ATLAS_PYTHON=py` no cmd, ou
> `$env:ATLAS_PYTHON = "py"` no PowerShell).

```bash
# Via npm (Node 18+ e Python 3.8+ no PATH):
npx -p atlas-agent-pack atlas install --recommended   # skills principais, refs fixadas
npx -p atlas-agent-pack atlas install impeccable       # ou uma de cada vez
npx -p atlas-agent-pack atlas list
npx -p atlas-agent-pack atlas search "skill discovery"
npx -p atlas-agent-pack atlas mcp-config
# ou instale globalmente: npm install -g atlas-agent-pack
# e use `atlas` e `atlas-mcp` diretamente.
```

O `atlas install` baixa cada ficha do catálogo no `pinned_ref` auditado (o
commit exato que foi revisado, licença na ficha) e copia as pastas de skill
para `~/.agents/skills/` por padrão. Use `--dir` para a pasta de outro host
(por exemplo `.muse/skills`), `--dry-run` para pré-visualizar e `--force`
para substituir uma cópia existente; sem `--force` nada é sobrescrito. Os
protocolos e skills próprios do ATLAS já vêm no pacote.

Como a instalação se comporta é escolha sua, feita uma vez só: o primeiro
`install` interativo pergunta entre **auto** (instala sem perguntar, o
padrão recomendado), **ask** (confirma cada instalação) e **catalog**
(nunca instala, só mostra a ficha). A escolha fica salva em
`~/.config/atlas/config.json` e muda quando quiser com
`atlas config install-mode <auto|ask|catalog>`; agentes e CI usam auto,
porque chamar o `install` já foi a decisão.

```bash
# Leia com qualquer editor, ou consulte localmente a partir de um clone:
python3 agent-pack/bin/atlas.py list
python3 agent-pack/bin/atlas.py search "skill discovery"
python3 agent-pack/bin/atlas.py read protocols/security-and-consent
python3 agent-pack/bin/atlas.py verify          # checagem estrutural

# Servidor MCP local opcional (stdio, somente-leitura):
python3 agent-pack/bin/atlas.py mcp-config
```

Os wrappers npm chamam os scripts Python incluídos no pacote; `ATLAS_PYTHON`
sobrescreve o interpretador se `python3` não for o nome certo na sua máquina.

Isso imprime uma configuração pronta para colar nos hosts que leem um bloco
JSON `mcpServers` (confira a documentação do seu host — alguns usam TOML ou
uma tela de configurações; o comando e os argumentos são os mesmos). O
caminho do servidor é absoluto por padrão porque vários hosts ignoram um
campo `cwd`; `--relative` escolhe a forma portátil:

```json
{
  "mcpServers": {
    "atlas": {
      "command": "python3",
      "args": ["/absolute/path/to/agent-pack/bin/atlas-mcp.py"]
    }
  }
}
```

Todo comando aceita `--json`. Python 3.8+, só biblioteca padrão. Os
comandos de consulta são somente-leitura e offline; o `install` é o único
que usa a rede e escreve, e só na pasta de skills que você apontar. Nada do
que é baixado é executado.

## Suporte de plataforma é DEMO

Agentes locais de desktop/CLI conseguem iniciar o servidor stdio. Agentes
web rodando na nuvem de um provedor **não** alcançam seu PC via stdio;
precisam de um endpoint remoto seguro ou de uma cópia explícita do pacote
no próprio sandbox. Nada disso está implementado. Toda entrada de
plataforma continua rotulada `DEMO` até existir um teste reproduzível
registrado — ver
[`agent-pack/knowledge/agent-systems/platform-support-demo.md`](agent-pack/knowledge/agent-systems/platform-support-demo.md).

## Como ele se parece

| Desktop | Mobile |
|---|---|
| ![O site do ATLAS em 1280px](docs/screenshots/desktop-1280.png) | ![O site do ATLAS em 390px](docs/screenshots/mobile-390.png) |

![A seção do catálogo de skills](docs/screenshots/catalog-1280.png)

São capturas reais do site, renderizadas em Chromium headless — não são
montagens. A versão do pacote nelas pode estar atrás da release atual; a
versão que vale está em [Status](#status).

## Verificando

```bash
python3 scripts/build_agent_pack.py   # regenera índice + zip
bash scripts/check_all.sh             # deve terminar com "All checks passed"
```

Dez etapas: estrutura do pacote, autochecagem do runtime, frescor do
índice, fidelidade do zip, testes de runtime, checks do site, espelho de
skills, fixture de evals, tarball npm e smoke tests dos wrappers e — quando o
WebKitGTK está disponível — checks de navegador num motor de layout real
(incluindo a busca ao vivo, a busca e os filtros do catálogo e o caminho sem
JavaScript). Rode `build_agent_pack.py` primeiro depois de editar o pacote; a
suíte só verifica.

`scripts/check_site.py` é análise estática; `scripts/test_browser.py`
renderiza no WebKitGTK. Nenhum dos dois é teste com leitor de tela. Não
leia "checks passed" como "acessível e verificado em todo lugar".

## Política de afirmações

Este repositório não afirma que o ATLAS elimina alucinações, garante
segurança ou melhora a precisão em qualquer porcentagem. Nenhuma avaliação
que sustente isso existe aqui. `agent-pack/evals/manager-cases.json`
especifica testes de comportamento; `scripts/run_evals.py` valida uma
gravação deles. Ele não chama nenhum modelo.

## Licenças

O material original do ATLAS — texto e código — é CC BY 4.0 (uma escolha
deliberada e explícita por enquanto; uma licença dupla para o código é
decisão do dono, não algo presumido aqui). Skills e padrões de terceiros
continuam sob suas próprias licenças e não são relicenciados aqui — ver
[`LICENSE`](LICENSE) e [`NOTICE.md`](NOTICE.md).
Todas as entradas do catálogo têm hoje a licença verificada no ref pinado,
com a data registrada no catálogo. A regra do **NOT VERIFIED** é
preventiva, para entradas futuras: se alguma for marcada assim, ela não
tem licença confirmada; não a redistribua.

## Status

Pacote `0.8.1`, snapshot de conhecimento `2026-12-20`. Experimental. A branch `main` está à frente da 0.8.1 publicada: o catálogo na `main` tem 57 entradas e 85 fontes registradas, das quais as quatro entradas /goal (fontes S82-S85) estão em Unreleased; a 0.8.1 publicada fechou com 53 entradas e 81 fontes. Ver
[`CHANGELOG.md`](CHANGELOG.md) e [`COMPATIBILITY.md`](COMPATIBILITY.md)
(as integrações de host continuam DEMO até um teste reproduzível ser
registrado lá).
