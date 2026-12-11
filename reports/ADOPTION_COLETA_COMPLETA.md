# Etapa adoption da coleta completa

Protocolo v0.5. Este arquivo nao e gerado pelo pipeline: e uma analise feita por IA (Claude) a partir das
fontes abaixo, para revisao do grupo. Ele descreve a etapa 4 (`python -m gm adoption --all`)
da coleta completa, feita entre 08/12/2026 16:08 e 10/12/2026 05:37 (horario de Brasilia).
Fontes: `run_completo.log`, `data/adoption.csv`, `data/skill_t0.csv`,
`data/checkpoints/adoption.jsonl` e `gm/adoption.py`.

## 1. Resultado

| Item | Valor |
|---|---:|
| Execucao | 08/12 16:08:37 - 10/12 05:37:15 (**37h29**, uma unica execucao) |
| ... dos quais com a maquina suspensa (tampa fechada) | ~1h50 (09/12 12:27 - 14:18) |
| Opcao | `--all` (t0 de repositorio e janelas para todos os repos, com ou sem `test_hint`) |
| Repositorios processados (todos os do `skills.csv`) | 26.289 |
| ... concluidos e gravados no checkpoint | 26.261 |
| ... com erro de API (fora do checkpoint, nao refeitos) | 28 |
| Skills com t0 calculado (`skill_t0.csv`, `status = ok`) | 87.187 de 87.252 |
| Repositorios com t0 de repositorio (`adoption.csv`, `status = ok`) | 26.259 |
| **Pre-elegiveis (`eligible_prescreen = True`)** | **5.685** |
| ... sem sinal de catalogo | **5.151** |
| Limite secundario / desistencias de rede | 0 / 0 |
| Esperas de cota (`cota esgotada (core)`) | 34 (uma por hora, normal) |
| Erros de rede (repetidos com sucesso) | 13 |

### 1.1 `data/skill_t0.csv` (uma linha por `SKILL.md`)

| status | Skills |
|---|---:|
| ok | 87.187 |
| error_404 | 57 |
| t0_not_found | 8 |

t0 por skill, por mes (committer date do commit mais antigo que toca o caminho no ramo padrao):

| Mes | Skills | Mes | Skills |
|---|---:|---|---:|
| antes de 2025-10 | 6 | 2026-05 | 9.447 |
| 2025-10 | 199 | 2026-06 | 7.198 |
| 2025-11 | 332 | 2026-07 | 8.250 |
| 2025-12 | 758 | 2026-08 | 7.117 |
| 2026-01 | 2.182 | 2026-09 | 7.399 |
| 2026-02 | 4.800 | 2026-10 | 10.958 |
| 2026-03 | 6.947 | 2026-11 | 11.265 |
| 2026-04 | 8.222 | 2026-12 (ate dia 8) | 2.107 |

Os 6 t0 anteriores a 10/2025 (5 em 2023, 1 em 2025-09) antecedem o formato Agent Skills;
provavelmente sao historicos importados ou arquivos renomeados para `SKILL.md`. Os 2
repositorios com t0 em 2023 nao estao entre os pre-elegiveis; o de 2025-09 esta. Convem olhar
a mao.

### 1.2 `data/adoption.csv` (uma linha por repositorio)

| status | Repositorios |
|---|---:|
| ok | 26.259 |
| error_404 | 26 |
| error_422 | 2 |
| t0_not_found | 2 |

Criterios de pre-elegibilidade, contados **separadamente** entre os 26.259 `ok` (um repositorio
pode falhar em mais de um):

| Criterio | Repositorios que falham |
|---|---:|
| janela pos incompleta (t0 + 90 d depois do inicio da execucao; t0 > 09/09/2026) | 9.576 |
| t0 = commit inicial do repositorio | 6.770 |
| arquivado | 5 |
| < 20 commits na janela pre | 15.764 |
| < 20 commits na janela pos | 10.999 |

Funil **em sequencia**, na ordem do `report.py`:

| Etapa | Repositorios |
|---|---:|
| t0 identificado | 26.259 |
| ... t0 diferente do commit inicial | 19.489 |
| ... janela pos completa ate a coleta (C = 0) | 12.454 |
| ... nao arquivado | 12.451 |
| ... >= 20 commits na janela pre | 6.807 |
| ... >= 20 commits na janela pos (**pre-elegiveis**) | **5.685** |
| ... sem sinal de catalogo (>= 10 `SKILL.md` ou "skill" no nome) | **5.151** |

Entre os 12.451 com janela pos completa, t0 diferente do commit inicial e nao arquivados:
5.644 tem < 20 commits na pre, 4.052 na pos e 2.930 nas duas.

Medianas entre os 26.259 `ok`: 5 dias de historico antes do t0, 9 commits na janela pre,
30 na pos. Entre os 5.685 pre-elegiveis: 114 na pre e 155 na pos.

## 2. Como funciona

Sequencial, pela API REST com o token (cota core, 5.000 req/h). Para cada repositorio do
`skills.csv`, em ordem alfabetica:

1. **t0 de cada skill** (todas): commit mais antigo do ramo padrao que toca o caminho
   (`/repos/<repo>/commits?sha=<ramo>&path=<caminho>`, 100 por pagina; com mais de uma pagina,
   pede a ultima). Grava SHA, data e permalink da versao de t0 (a que o codebook classifica).
2. **t0 do repositorio** (com `--all`, para todos): menor t0 entre as skills; depois o commit
   mais antigo do repositorio e a contagem de commits nas janelas pre `[t0 - 90 d, t0]` e pos
   `[t0 + C, t0 + C + 90 d]` (`per_page=1` + cabecalho `Link`).
3. **Pre-elegibilidade:** >= 20 commits em cada janela, janela pos encerrada no inicio da
   execucao, t0 diferente do commit inicial e repositorio nao arquivado.

Checkpoint: uma linha por repositorio concluido em `data/checkpoints/adoption.jsonl` (fora do
git). Repositorios com erro de API nao entram no checkpoint; relancar o mesmo comando refaz so
eles. A chave inclui a escolha `--all`.

**Mudanca de codigo usada nesta execucao (sem alteracao desde o handoff):** t0 por skill em
`data/skill_t0.csv` e checkpoint por repositorio. `md5sum gm/adoption.py` =
`25897dc00e6aa1a50b5b433a5cfe8e2d`.

## 3. Andamento

- **Limitado pela cota.** As 5.000 requisicoes da hora acabavam em ~45-50 min; o cliente
  esperava o reset (~10-15 min). Ritmo de ~650-680 repositorios por hora, ~6,7 requisicoes
  por repositorio em media.
- **Catalogos** gastam muitas requisicoes sem gravar no checkpoint:
  `gabrielmoreira/agent-skills-mirror` (1.616 skills, ~25 min) e
  `majiayu000/claude-skill-registry-data` (2.160 skills, ~45 min, com consultas mais lentas,
  ~50 req/min).
- **Suspensao.** O `systemd-inhibit --what=idle:sleep` nao bloqueia a suspensao por tampa:
  em 09/12 12:27 a tampa foi fechada e a maquina dormiu ate 14:18. O processo sobreviveu,
  teve um timeout de leitura ao acordar e continuou. A partir de 14:30 foi acrescentado um
  bloqueio separado (`--what=handle-lid-switch:sleep`), encerrado ao fim da etapa.
- **Erros de rede:** 13 (12 `Remote end closed connection`, 1 timeout apos a suspensao),
  todos recuperados na repeticao automatica.

## 4. Repositorios com erro (28, nao refeitos por decisao do usuario)

- **26 com HTTP 404** na consulta de commits: repositorio ou ramo apagado, renomeado ou
  privado depois da etapa metadata (08/12). Somam 57 skills com `error_404`.
- **2 com HTTP 422** ("The request is taking too long to process") numa consulta de nivel de
  repositorio (commit inicial ou contagem de janela): `foersben/taxon-vision-mlops` e
  `rahulsurwade08/checkexploit`. O cliente nao repete 422.
- 2 repositorios com `t0_not_found` (`SegunAdewola/mini-fsd`, `outcomeeng/plugins`).

Para refaze-los: `python -m gm adoption --all` (so os 28 seriam processados; minutos).

## 5. Observacoes para as proximas etapas

- **`--all` mudou o resultado:** 2.215 dos 5.685 pre-elegiveis nao tem nenhuma skill com
  `test_hint`. Sem `--all`, ficariam sem janelas e fora do funil.
- **Janela pre truncada:** 3.205 dos 5.685 pre-elegiveis (56%) tem < 90 dias de historico
  antes do t0. Decisao pendente desde o piloto (secao 7 do `RESULTADOS_PILOTO.md`).
- **Pasta da skill de t0** entre os 5.151 sem sinal de catalogo: harness
  (`.<ferramenta>/skills/...`) 3.363, outra pasta 1.738, raiz 50.
- Detalhes do funil completo e das implicacoes em `RESULTADOS_COLETA_COMPLETA.md`.
