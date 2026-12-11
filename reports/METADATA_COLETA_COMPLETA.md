# Etapa metadata da coleta completa

Protocolo v0.5. Este arquivo nao e gerado pelo pipeline: e uma analise feita por IA (Claude) a partir das
fontes abaixo, para revisao do grupo. Ele descreve a etapa 2 (`python -m gm metadata`)
da coleta completa, feita em 08/12/2026 (horario de Brasilia).
Fontes: `run_completo.log`, `data/repos.csv`, `data/checkpoints/metadata.jsonl` e `gm/metadata.py`.

## 1. Resultado

| Item | Valor |
|---|---:|
| Execucao | 08/12 10:24:02 - 12:53:24 (**2h29**, uma unica execucao) |
| Repositorios consultados (todos os do discover) | 48.586 |
| ... com metadados (`status = ok`) | 48.564 |
| ... `not_found` (apagados, renomeados sem redirecionamento ou privados) | 22 |
| Consultas GraphQL (lotes de 40) | 1.215 |
| Erros, bloqueios secundarios, `GraphQL sem dados` | 0 |
| Linguagem principal Python (`is_target_language`) | 26.958 (55% dos `ok`) |
| ... fork / mirror | 0 / 0 |
| ... arquivados (saem so na pre-elegibilidade do adoption) | 5 |
| **Candidatos para a etapa skills** | **26.958** |
| ... com >= 1 arquivo de nome exato `SKILL.md` | 26.289 |
| Arquivos `SKILL.md` (nome exato) nos candidatos | 87.252 |

Outras linguagens principais dos 48.564: TypeScript 6.054, JavaScript 3.421, Shell 3.292,
sem linguagem 1.728, HTML 1.627, Rust 1.112, Go 700. No piloto, Python era 61%.

## 2. Como funciona

1. Le os repositorios distintos de `data/raw/skill_files.jsonl` (todos, inclusive os que so
   tem arquivos de nome parecido com `SKILL.md`).
2. Consulta a API GraphQL em lotes de 40 repositorios por requisicao: linguagem principal e
   bytes por linguagem (`py_bytes_share`), fork, mirror, arquivado, template, datas de criacao
   e ultimo push, estrelas, forks, tamanho, ramo padrao e numero de commits nele, licenca,
   topicos e descricao.
3. Cada lote concluido e gravado em `data/checkpoints/metadata.jsonl`; uma retomada pula os
   lotes ja gravados (nao foi preciso). Se uma resposta vier sem dados, a etapa para em vez de
   marcar os 40 repositorios como `not_found`.
4. Ao final grava `data/repos.csv` com `n_skill_files_found` (quantos `SKILL.md` de nome
   exato o discover achou no repositorio) e `is_target_language` (linguagem principal = Python).

## 3. Andamento

O ritmo ficou estavel em ~3.200-3.360 repositorios a cada 10 min (~0,18 s/repo), um pouco
acima do previsto pelo piloto (~0,22 s/repo; estimativa de ~3 h). Cada consulta de 40
repositorios custou ~1 ponto da cota GraphQL (5.000/h); a cota nunca ficou abaixo de ~4.680.
O limite secundario, que dominou o tempo do discover, nao apareceu nenhuma vez.

## 4. Observacoes para as proximas etapas

- **Catalogos.** Entre os candidatos, 1.230 repositorios com >= 10 `SKILL.md` somam 38.373
  arquivos (44%); 51 com >= 100 somam 13.173; os maiores tem 2.160, 1.616 e 708. Filtro de
  catalogo nao foi pedido; o `report.py` apenas os marca.
- **Repositorios recentes.** 24.078 dos 26.958 candidatos (89%) foram criados a partir de
  outubro/2025. Como a janela pos precisa estar encerrada (t0 + 90 dias <= data da coleta),
  boa parte deve sair na pre-elegibilidade do adoption.
- **Porte.** Mediana de 0 estrelas e 76 commits no ramo padrao entre os candidatos;
  618 dos 48.564 repositorios sao templates (nao e criterio de exclusao).

## 5. Estimativas refeitas com os numeros reais

| Etapa | Estimativa | Base |
|---|---|---|
| skills | ~17 h | 87.252 downloads de raw.githubusercontent.com (~0,7 s cada, sem cota da API); catalogos (>= 10) ~7,5 h |
| adoption | ~31 h | ~92 mil req de t0 por skill + ~62 mil para ~15,5 mil repos com indicio de teste (59% no piloto); 5.000 req/h; catalogos ~9 h |
| report | segundos | sem rede |

A estimativa do adoption sera refeita com o numero real de repositorios com `test_hint`
depois da etapa skills.
