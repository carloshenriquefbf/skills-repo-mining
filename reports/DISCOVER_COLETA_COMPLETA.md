# Etapa discover da coleta completa: como funcionou e o que atrapalhou

Protocolo v0.5. Este arquivo nao e gerado pelo pipeline: e uma analise feita por IA (Claude) a partir das
fontes abaixo, para revisao do grupo. Ele descreve a etapa 1 (`python -m gm discover`)
da coleta completa, feita entre 07/12/2026 19:41 e 08/12/2026 06:42 (horario de Brasilia).
Fontes: `run_completo.log`, `data/raw/search_log.jsonl`, `data/raw/skill_files.jsonl`,
`data/raw/count_log.jsonl` e `gm/discover.py`, `gm/gh.py`.

## 1. Resultado

| Item | Valor |
|---|---:|
| Consulta | `filename:SKILL.md pytest` |
| `total_count` da consulta (`count`, 07/12/2026) | 159.488 |
| Faixa de tamanho coberta | 0..400.000 bytes, sem lacunas |
| Particoes concluidas (folhas) | 238 |
| Particoes divididas | 145 |
| Particoes saturadas (> 1000 resultados em 1 byte) | 0 |
| Respostas com `incomplete_results` | 0 |
| Linhas em `skill_files.jsonl` | 169.364 |
| Arquivos unicos (repositorio + caminho) | **158.039** |
| Repositorios distintos | **48.586** |
| ... so arquivos com nome exato `SKILL.md` | 153.048 arquivos em 47.501 repositorios |
| Conteudos distintos (`blob_sha`) | 86.427 |
| Tempo total das tres execucoes | ~10 h (1h31 + 21 min + 8h07) |

## 2. Como o discover funciona

1. **Busca de codigo.** Cada consulta de `config.toml` vai para a API REST `/search/code`,
   que so indexa o ramo padrao, arquivos < 384 KB e exclui forks por padrao.
2. **Teto de 1000 resultados.** A API devolve no maximo 1000 itens por consulta
   (10 paginas de 100), mesmo quando o `total_count` e maior. Para ver todos, a consulta
   e dividida pelo qualificador `size:` (tamanho do arquivo em bytes).
3. **Particionamento binario.** O discover comeca em `size:0..400000`. Se o `total_count`
   passa de 1000, a faixa e dividida ao meio (`0..200000` e `200001..400000`) e cada
   metade e testada de novo, recursivamente, ate cada faixa ter no maximo 1000
   resultados. So entao as paginas da faixa sao baixadas.
4. **Registro.** Cada faixa concluida entra em `search_log.jsonl` com `"status": "done"`,
   o `total_count` e o numero de linhas obtidas (`retrieved`). Cada faixa dividida entra
   com `"status": "split"`. Os arquivos encontrados vao para `skill_files.jsonl`.
5. **Retomada.** Ao recomecar, o discover pula as faixas `done` e vai direto para as
   metades das faixas `split`, sem gastar uma busca para descobrir de novo que elas
   passam de 1000. As faixas divididas antes de esse registro existir sao deduzidas a
   partir das folhas concluidas (`_known_splits` em `gm/discover.py`).
6. **Ritmo.** As buscas saem no maximo a cada `search_interval_seconds = 11` s. Quando o
   GitHub bloqueia, o cliente (`gm/gh.py`) espera o `Retry-After` e, se o bloqueio
   secundario se repete em sequencia, aumenta a espera (60, 120, 240, 480, depois 900 s).

A faixa mais estreita foi `size:3249..3272` (24 bytes, 687 resultados); a mais larga,
`size:200001..400000` (137 resultados). Os arquivos pequenos (2-10 KB) sao os mais densos.

## 3. Linha do tempo

| Execucao | Horario | Faixa coletada | Como terminou |
|---|---|---|---|
| 1a | 07/12 19:41-21:12 | 0..6.250 bytes (87 folhas, 62.375 linhas) | Parada manual: limite secundario repetido, vazao caiu de ~8.500 para ~200 arquivos/10 min |
| 2a | 07/12 21:44-22:05 | nada novo | Parada manual: 20 bloqueios em 20 min, 0 arquivos novos |
| 3a | 07/12 22:35 - 08/12 06:42 | 6.251..400.000 bytes (151 folhas, 106.989 linhas) | Concluida |

Entre a 2a e a 3a execucao o projeto mudou de maquina; isso nao muda nada para o GitHub,
porque os limites valem por conta.

## 4. Empecilhos e o que foi feito

### 4.1 Teto de 1000 resultados por consulta

A consulta inteira tem ~160 mil resultados, entao precisou ser dividida em 238 faixas,
com 145 buscas so para decidir onde dividir. Funcionou: nenhuma faixa saturou (nao houve
1 byte com mais de 1000 arquivos). Custo: das ~1.950 buscas bem-sucedidas, ~12% foram
sondagens de divisao.

### 4.2 Cota primaria da busca de codigo (10 req/min)

Na 1a execucao as buscas saiam em rajada (1-2 s entre elas) ate a cota de 10/min
acabar, e entao o cliente esperava ~45-50 s ("cota esgotada (code_search)" no log,
68 vezes). Isso e espera normal e nao causou erro.

### 4.3 Limite secundario do GitHub (HTTP 429 + `Retry-After`)

O GitHub tem um limite nao documentado em numeros, aplicado a padroes de uso "abusivos",
alem da cota de 10/min. Ele e por conta, nao por token nem por maquina.

- **1a execucao:** apos ~70 min de rajadas de 10/min, comecaram os bloqueios (20:51).
  O cliente respeitava o `Retry-After` (2-86 s) e tentava de novo logo em seguida; houve
  53 bloqueios em 21 min e a vazao caiu para ~200 arquivos/10 min. A execucao foi parada.
- **2a execucao (apos 32 min de pausa):** o codigo de entao nao sabia que faixas ja tinham
  sido divididas e recomecou sondando da raiz (`size:0..400000`, `0..200000`, ...). Cada
  sondagem era uma busca, e o limite secundario voltou na hora: 20 bloqueios em 20 min,
  nenhum arquivo novo. Parada de novo.

**Ajustes feitos antes da 3a execucao** (aprovados pelo usuario; o intervalo de 11 s esta
registrado em `config.toml`):

1. Espacamento minimo de 11 s entre buscas (~5,5/min em vez de rajadas de 10/min).
2. Registro das faixas divididas (`"status": "split"`) e deducao das antigas, para a
   retomada nao repetir sondagens.
3. Espera crescente quando o 429 se repete (60, 120, 240, 480, 900 s).
4. `gm/report.py` passou a contar so faixas `"done"` (as `"split"` nao sao folhas).

**3a execucao, com os ajustes:** o limite secundario continuou aparecendo, mas sempre
isolado: 236 bloqueios, todos "1o seguido" (a busca seguinte passava) e quase todos com
espera de 60 s. Nao houve nenhum erro, nenhuma cota primaria esgotada e nenhum bloqueio
em sequencia. O preco foi o tempo:

| Componente | Tempo aproximado |
|---|---:|
| Espacamento entre ~1.220 buscas (145 sondagens + 1.078 paginas) | ~3,7 h |
| Esperas apos 236 bloqueios secundarios (~60 s cada) | ~3,9 h |
| Rede e processamento | ~0,5 h |
| **Total** | **8h07** |

Ou seja, a estimativa previa (~3-3,5 h) so considerava o espacamento; os bloqueios
isolados quase dobraram o tempo. Vazao da 3a execucao:

| Ate | Linhas em `skill_files.jsonl` | Novas no periodo |
|---|---:|---:|
| 22:35 (inicio) | 62.375 | |
| 23:05 | 73.110 | 10.735 em 30 min |
| 00:00 | 86.132 | 13.022 |
| 01:00 | 98.883 | 12.751 |
| 02:00 | 113.350 | 14.467 |
| 03:00 | 126.137 | 12.787 |
| 04:00 | 140.144 | 14.007 |
| 05:00 | 151.692 | 11.548 |
| 06:00 | 162.148 | 10.456 |
| 06:42 (fim) | 169.364 | 7.216 em 42 min |

Media: ~220 linhas/min. O primeiro bloqueio veio ~23 min apos o inicio; depois disso, um
a cada ~2 min. Criterio de parada usado no acompanhamento (do `HANDOFF.md`): menos de
~2 mil arquivos novos em 20 min. Nunca foi atingido (minimo observado: ~3.000 em 20 min).

### 4.4 `total_count` aproximado

O `total_count` da API nao e exato e muda entre chamadas: a mesma raiz `size:0..400000`
deu 159.488 as 19:41 e 161.536 as 21:44; a soma das 238 folhas da 159.650; e o numero de
arquivos unicos coletados e 158.039. Por isso a comparacao "coletado x total" so vale como
ordem de grandeza. Como no piloto, a soma das faixas fica perto do total da consulta, o
que indica que o particionamento cobre a consulta inteira.

### 4.5 Paginacao com repeticoes: parte dos resultados pode nao ter vindo

**Achado desta analise, ainda nao discutido.** A busca ordena por relevancia ("best
match") e, ao paginar, repete itens: 169.364 linhas para 158.039 arquivos unicos
(~11 mil repeticoes). Como uma faixa nunca rende mais que 10 paginas, cada repeticao
ocupa o lugar de um item que nao aparece.

Comparando, em cada faixa, os arquivos unicos obtidos com o `total_count`:

| Item | Valor |
|---|---:|
| Faixas com menos unicos que o `total_count` | 84 de 238 |
| Diferenca somada | 7.791 (4,9% da soma dos `total_count`) |
| ... na 1a execucao / na 3a | 3.498 / 4.293 |
| Pior faixa | `size:4592..4688`: `total_count` 980, 1000 linhas, so 487 unicas |

Como o `total_count` e aproximado (4.4), 7.791 e um limite superior do que ficou de fora,
nao uma contagem exata. O problema nao depende do limite de taxa: aconteceu nas duas
execucoes e em faixas sem nenhum bloqueio. A perda nao e aleatoria em relacao ao ranking
de relevancia, o que deve ser registrado como limitacao da amostra.

Possivel mitigacao (nao implementada, so sugestao): rebuscar essas 84 faixas divididas em
faixas menores, para que cada uma caiba em poucas paginas, e medir se as repeticoes caem.
Custo estimado: algumas centenas de buscas (1-2 h no ritmo atual).

### 4.6 Catalogos e conteudo copiado

Os arquivos estao muito concentrados: 1.905 repositorios com 10 ou mais `SKILL.md` somam
65.606 arquivos (43% dos com nome exato). Os maiores tem de 900 a 5.465 arquivos
cada (diretorios e espelhos de skills). Alem disso, os 158 mil arquivos tem so 86.427
conteudos distintos: muitas skills sao copias identicas em repositorios diferentes. Isso
nao afeta o discover, mas encarece `skills` e `adoption` e reforca a necessidade de
marcar catalogos no relatorio (o `report.py` ja marca >= 10 `SKILL.md` ou "skill" no nome).

### 4.7 Outros detalhes operacionais

- A coleta parcial antiga (`data/raw/parcial_20261125/`) foi posta de lado para que todos
  os dados do discover sejam de uma unica coleta (07-08/12/2026).
- Arquivos com nome parecido mas nao exato (`skill.md`, `pytest-skill.md`, ...) entram na
  busca: 4.991 dos 158.039. Eles sao descartados nas etapas seguintes.

## 5. Implicacoes para o protocolo

1. **Cobertura:** a consulta foi coberta em toda a faixa de tamanho, sem faixas saturadas,
   mas com ate ~4,9% de itens possivelmente nao recuperados por repeticoes na paginacao
   (4.5). Registrar como limitacao ou mitigar antes das etapas seguintes.
2. **Data de referencia da coleta:** 07/12/2026 19:41 a 08/12/2026 06:42.
3. **Parametro novo:** `search_interval_seconds = 11` (`config.toml`, 07/12/2026).
4. **Custo real:** ~1.950 buscas bem-sucedidas (fora as sondagens repetidas da 2a execucao) + ~310 bloqueadas para ~158 mil arquivos;
   ~10 h de relogio. Para outras consultas candidatas (ex.: `filename:SKILL.md tdd`,
   171.776 resultados), contar com ~8-9 h cada no mesmo ritmo.
