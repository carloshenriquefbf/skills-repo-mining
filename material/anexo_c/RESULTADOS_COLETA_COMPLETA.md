# Resultados da coleta completa via API do GitHub

Protocolo v0.5. Este arquivo nao e gerado pelo pipeline: e uma analise feita por IA (Claude) a partir das
fontes abaixo, para revisao do grupo. Ele consolida as quatro etapas da coleta completa
(07/12/2026 19:41 - 10/12/2026 05:37). O `summary.md` e o `funnel.csv` desta pasta sao gerados
pelo `python -m gm report` (11/12/2026) e sobrescritos a cada execucao. Detalhes de cada etapa:
`DISCOVER_COLETA_COMPLETA.md`, `METADATA_COLETA_COMPLETA.md`, `SKILLS_COLETA_COMPLETA.md` e
`ADOPTION_COLETA_COMPLETA.md`.

## 1. Execucao

| Etapa | Periodo | Duracao | Saida |
|---|---|---|---|
| discover | 07/12 19:41 - 08/12 06:42 | ~10 h (3 execucoes) | `data/raw/skill_files.jsonl` |
| metadata | 08/12 10:24 - 12:53 | 2h29 | `data/repos.csv` |
| skills | 08/12 14:11 - 15:08 | 57 min | `data/skills.csv` |
| adoption (`--all`) | 08/12 16:08 - 10/12 05:37 | 37h29 (~1h50 suspensa) | `data/skill_t0.csv`, `data/adoption.csv` |
| report | 11/12 20:02 | segundos | `reports/summary.md`, `reports/funnel.csv` |

Consulta: `filename:SKILL.md pytest`. Janelas de 90 dias, carencia C = 0 (provisoria),
minimo de 20 commits por janela.

## 2. Funil de selecao (Anexo C), na mesma base

O `funnel.csv` gerado mistura bases nas duas primeiras linhas (153.048 arquivos e 47.501 repos
contam so nomes exatos `SKILL.md`; a linha seguinte, 48.564, conta todos os repositorios) e
ainda lista o `test_hint` como etapa, embora com `--all` ele nao filtre nada. A tabela abaixo
usa repositorios em todas as linhas e deixa o `test_hint` como informacao a parte.

| Etapa | Repositorios |
|---|---:|
| Distintos retornados pela busca (158.039 arquivos unicos) | 48.586 |
| ... com metadados obtidos (22 `not_found`) | 48.564 |
| ... nao fork / nao mirror | 48.564 |
| ... linguagem principal Python | 26.958 |
| ... com >= 1 arquivo de nome exato `SKILL.md` (87.252 skills) | 26.289 |
| ... t0 identificado (28 erros de API, 2 `t0_not_found`) | 26.259 |
| ... t0 diferente do commit inicial | 19.489 |
| ... janela pos completa ate a coleta (t0 <= 09/09/2026) | 12.454 |
| ... nao arquivado | 12.451 |
| ... >= 20 commits em cada janela (**pre-elegiveis**) | **5.685** |
| ... sem sinal de catalogo de skills (verificar manualmente) | **5.151** |

Triagem por palavra-chave (`test_hint`, nao e o codebook): 15.275 dos 26.289 repositorios
com `SKILL.md`; 3.470 dos 5.685 pre-elegiveis; 3.063 dos 5.151 sem sinal de catalogo.

## 3. Metricas preliminares

**M1 (triagem, antes do codebook):** 15.275 repositorios Python com ao menos um `SKILL.md`
com indicio de teste (36.610 de 87.252 skills). O M1 final depende da codificacao C1-C6.

**M3: t0 de repositorio por mes**

| Mes | Todos (26.259) | Pre-elegiveis (5.685) |
|---|---:|---:|
| antes de 2025-10 | 3 | 1 |
| 2025-10 | 75 | 33 |
| 2025-11 | 122 | 42 |
| 2025-12 | 220 | 57 |
| 2026-01 | 673 | 211 |
| 2026-02 | 1.349 | 567 |
| 2026-03 | 2.025 | 645 |
| 2026-04 | 2.183 | 687 |
| 2026-05 | 2.194 | 711 |
| 2026-06 | 2.259 | 751 |
| 2026-07 | 2.472 | 914 |
| 2026-08 | 2.339 | 793 |
| 2026-09 | 2.666 | 273 (ate dia 9) |
| 2026-10 | 3.557 | - |
| 2026-11 | 3.391 | - |
| 2026-12 | 731 | - |

As adocoes crescem continuamente desde o lancamento do formato (10/2025). Com janela pos de
90 dias, 9.576 repositorios (36%) ainda nao podem ser avaliados: adotaram depois de 09/09/2026.

**Atividade nas janelas:** mediana de 9 commits na pre e 30 na pos entre os 26.259; 114 e 155
entre os pre-elegiveis. As contagens incluem merges e bots.

## 4. Interpretacao

### 4.1 Viabilidade

Pelo criterio de N (secao 8 do protocolo, N >= 30 na regra de contingencia), o estudo e
viavel com folga: 5.151 pre-elegiveis sem sinal de catalogo. No piloto eram 64 de 207
repositorios triados. Os outros criterios de prosseguimento (kappa >= 0,70; extracao de M4-M6
sem intervencao em 9 de 10 repositorios) ainda nao foram avaliados.

### 4.2 O N de 5.151 e um limite superior

As mesmas duas questoes do piloto continuam abertas e pedem decisao do grupo:

**a) Onde esta a skill de t0** (5.151 sem sinal de catalogo):

| Pasta | Repositorios | Leitura |
|---|---:|---|
| Harness (`.claude/skills`, `.agents/skills`, `.github/skills`...) | 3.363 | uso no proprio projeto, quase certamente |
| Outra pasta (`skills/`, `docs/`...) | 1.738 | ambiguo: skill distribuida ou de desenvolvimento |
| Raiz do repositorio | 50 | o repositorio e a propria skill |

**b) Historico curto antes da adocao.** 3.205 dos 5.685 pre-elegiveis (56%) tem < 90 dias de
historico antes do t0 (janela pre truncada). Entre os 5.151 sem sinal de catalogo, 2.321 tem a
janela pre completa.

**Combinando os dois criterios mais estritos** (pasta de harness e janela pre completa):
**1.598** repositorios (1.070 deles com `test_hint`). Ainda bem acima de 30.

### 4.3 `test_hint` e `--all`

2.215 dos 5.685 pre-elegiveis (39%) nao tem skill com `test_hint`. Como a classificacao de
teste vem do codebook, rodar o adoption com `--all` evitou excluir esses repositorios pela
triagem por palavra-chave. Como a unica consulta do discover foi `filename:SKILL.md pytest`,
quase todo `SKILL.md` tem algum termo de teste no corpo; o `test_hint` olha so `name` e
`description`.

## 5. Limitacoes

- **Cobertura da busca:** ate ~4,9% dos resultados possivelmente nao recuperados por repeticoes
  na paginacao (`DISCOVER_COLETA_COMPLETA.md`, 4.5). Perda nao aleatoria em relacao ao ranking.
- **Uma unica consulta** (`pytest`): enviesa para skills que citam pytest em algum lugar.
- **Versao atual vs. versao de t0:** o `skills.csv` tem a versao atual do ramo padrao; a versao
  a codificar e a de t0 (`permalink` no `skill_t0.csv`).
- **t0 via `commits?path=`** nao segue renomeacoes (t0 = chegada ao caminho atual); 6 skills
  tem t0 anterior ao formato Agent Skills.
- **Contagens por janela** incluem merges e bots; M4-M6 serao extraidas do clone.
- **28 repositorios com erro** de API nao foram refeitos (26 apagados ou privados, 2 com
  timeout do GitHub); impacto desprezivel no N.
- **Filtro de catalogo** e heuristico (>= 10 `SKILL.md` ou "skill" no nome).

## 6. Decisoes pendentes para o grupo

1. Exigir pasta de harness?
2. Aceitar janela pre truncada, exigir historico minimo ou usar a duracao efetiva como
   covariavel?
3. Excluir ou verificar a mao os 534 possiveis catalogos entre os pre-elegiveis?
4. Valor da carencia C.
5. Registrar a limitacao de cobertura (5) ou mitigar rebuscando as 84 faixas com repeticoes.
6. Como amostrar os pre-elegiveis para a codificacao, dado que o N e muito maior que o previsto.

## 7. Proximos passos

1. Inspecao manual de uma amostra dos pre-elegiveis: catalogo? skill do proprio projeto? de teste?
2. Calibracao do codebook (C1-C6): 2 codificadores, kappa >= 0,70, sobre a versao de t0.
3. Regras do Anexo B e piloto de extracao de M4-M6 por clone em 10 repositorios.
4. Corrigir a base das duas primeiras linhas do funil no `report.py` (e tirar o `test_hint`
   do funil quando a coleta usar `--all`).
