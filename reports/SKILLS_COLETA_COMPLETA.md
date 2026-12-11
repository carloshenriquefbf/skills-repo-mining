# Etapa skills da coleta completa

Protocolo v0.5. Este arquivo nao e gerado pelo pipeline: e uma analise feita por IA (Claude) a partir das
fontes abaixo, para revisao do grupo. Ele descreve a etapa 3 (`python -m gm skills`)
da coleta completa, feita em 08/12/2026 (horario de Brasilia).
Fontes: `run_completo.log`, `data/skills.csv`, `data/skills/` e `gm/skills.py`.

## 1. Resultado

| Item | Valor |
|---|---:|
| Execucao | 08/12 14:11:14 - 15:08:51 (**57 min**, uma unica execucao) |
| Downloads simultaneos (`WORKERS`) | 8 |
| Repositorios candidatos (Python, nao fork, nao mirror) | 26.958 |
| ... com >= 1 `SKILL.md` de nome exato (linhas do `skills.csv` por repo) | 26.289 |
| Arquivos `SKILL.md` (linhas de `data/skills.csv`) | 87.252 |
| ... baixados (`fetched = True`) | 87.188 (1,8 GB em `data/skills/`) |
| ... nao encontrados no ramo padrao atual (`fetched = False`, HTTP 404) | 64, em 33 repos |
| ... baixados sem cabecalho YAML (`has_frontmatter = False`) | 2.079 (2,4%) |
| ... com cabecalho mas `name` vazio / `description` vazia | 531 / 265 |
| **Skills com `test_hint`** | **36.610 (42%)** |
| **Repositorios com >= 1 skill com `test_hint`** | **15.275 (58% dos 26.289)** |
| Skills sem `test_hint` mas com termo de teste no corpo (`test_terms_body`) | 50.228 |
| Limite de taxa / erros de rede | 0 / 1 (14:46:28, `Connection reset by peer`, repetido com sucesso) |
| Arquivos `.part` restantes | 0 |

`md5sum data/skills.csv` = `ff41e24f0049692335c87cd08fc95415`.

Os 669 candidatos sem linha no `skills.csv` so tem arquivos de nome parecido com
`SKILL.md` (ex.: `skill.md`), que nao entram na etapa.

## 2. Como funciona

1. `candidate_repos()` le `data/repos.csv` e fica com `status = ok`, linguagem principal
   Python, nao fork, nao mirror. Arquivados continuam (saem na pre-elegibilidade do adoption).
2. Do `data/raw/skill_files.jsonl`, so arquivos de nome exato `SKILL.md` nesses repos.
3. Cada arquivo e baixado de `raw.githubusercontent.com/<repo>/<ramo padrao>/<caminho>`
   (sem cota da API; **versao atual do ramo padrao**, nao a do commit visto no discover) e
   guardado em `data/skills/<dono>__<repo>/<caminho>`. Copias ja existentes sao relidas do
   disco (etapa retomavel). 404 vira `fetched = False`.
4. Le o cabecalho YAML (`name`, `description`) e marca `test_hint` quando eles batem com a
   `test_regex` do `config.toml`; `test_terms_body` registra ate 15 termos achados no corpo,
   sem afetar a marca. **E triagem por palavra-chave, nao o codebook.**
5. Grava `data/skills.csv`, uma linha por `SKILL.md`, marcado ou nao.

**Mudanca de codigo usada nesta execucao (sem commit):** downloads em paralelo
(`ThreadPoolExecutor`, `WORKERS = 8`, constante em `gm/skills.py`, nao no `config.toml`).
O corpo do loop virou `_skill_row` com a mesma logica; as linhas saem na ordem da versao
sequencial. Cada copia e gravada como `.part` e renomeada, para que uma interrupcao nao
deixe arquivo truncado que a retomada reaproveitaria. `md5sum gm/skills.py` =
`6d08503add2fdc26dc00dad6d8533cf9`.

**Teste offline nao executado.** O `HANDOFF_SKILLS.md` previa rodar a versao paralela sobre
o piloto (sem rede) e conferir que o `skills.csv` sai identico ao `data/pilot/skills.csv`
antes do lancamento; por decisao do usuario, a etapa foi lancada direto. O teste continua
possivel a qualquer momento (segundos, so le `data/pilot/`). `data/pilot/` e
`reports/pilot/` nao foram alterados (nenhum arquivo modificado desde o inicio da sessao).

## 3. Andamento

Ritmo estavel de ~1.450-1.530 arquivos/min do inicio ao fim (amostras do log:
12.700 as 14:20, 27.900 as 14:30, 43.400 as 14:40, 58.700 as 14:50, 73.800 as 15:00), cerca
de 2,5x o previsto para 8 downloads simultaneos (~600/min). A versao sequencial levaria ~17 h.
`raw.githubusercontent.com` nao devolveu nenhum 429 a ~25 req/s.

## 4. Triagem por palavra-chave (`test_hint`)

A marca e ampla: 42% das skills e 58% dos repositorios. Termos mais frequentes no
`name`/`description` das skills marcadas: `test` 18.786, `tests` 17.682, `testing` 11.106,
`pytest` 8.199, `coverage` 5.137, `tdd` 3.993, `fixtures` 2.474, `e2e` 2.003,
`end-to-end` 1.552, `qa` 1.476. No piloto: 310 de 629 skills (49%) e 207 de 351 repos (59%).

Quase todo arquivo baixado tem algum termo de teste no corpo (36.610 marcados + 50.228 so
no corpo ~ 86.838 de 87.188), o que e esperado: a unica consulta do discover foi
`filename:SKILL.md pytest`.

Repositorios por numero de `SKILL.md` (e quantos tem `test_hint`):

| `SKILL.md` no repo | Repos | Skills | Repos com `test_hint` |
|---|---:|---:|---:|
| 1 | 14.868 | 14.868 | 6.596 (44%) |
| 2-4 | 8.158 | 20.939 | 5.735 (70%) |
| 5-9 | 2.033 | 13.072 | 1.774 (87%) |
| 10-99 | 1.179 | 25.200 | 1.120 (95%) |
| >= 100 | 51 | 13.173 | 50 (98%) |

Catalogos (>= 10 `SKILL.md`): 1.230 repos com 38.373 skills (44%); 15.243 skills com
`test_hint` em 1.170 desses repos. Os maiores tem 2.160, 1.616 e 708 skills. Mediana de
1 skill por repo (media 3,3).

Onde ficam as skills (primeiro nivel de `skills_root`): `skills/` 17.140, `.claude/` 15.495,
`.agents/` 9.933, `plugins/` 3.887, raiz do repo 2.835, `.github/` 1.876, `.agent/` 1.838.
Tamanho mediano de um `SKILL.md`: 7,8 KB (maximo 330 KB).

## 5. Observacoes para o adoption

- **t0 por skill** cobre as 87.252 skills (inclusive as 64 com 404: o historico do caminho
  pode existir mesmo com o arquivo apagado).
- **t0 por repositorio** so para os 15.275 repos com `test_hint` (70.479 skills nesses
  repos). Rodar com `--all` estenderia para os 26.289 (+11.014 repos, ~+44 mil req, ~+9 h).
  A escolha entra na chave do checkpoint: mudar depois refaz todos os repositorios.
- Como a marca pega 58% dos repos, ela pouco reduz o custo; o conflito com "nao usar
  `test_hint` para excluir" continua aberto (ver `HANDOFF_ADOPTION.md`).

## 6. Estimativas refeitas com os numeros reais

| Etapa | Estimativa | Base |
|---|---|---|
| adoption | **~31 h** (ate ~40 h se a latencia limitar) | ~96 mil req de t0 (87.252 skills x ~1,1) + ~61 mil req de janelas (15.275 repos x ~4); cota de 5.000 req/h; catalogos ~8 h. Latencia medida de uma chamada simples a API: ~0,43 s; consultas `commits?path=` tendem a ser mais lentas, e acima de ~0,7 s por requisicao o ritmo sequencial fica abaixo da cota |
| report | segundos | sem rede |
