# Resultados preliminares da API do GitHub

Coleta: 2026-12-11. Consultas: `filename:SKILL.md pytest`

Particoes da busca: 238 (truncadas no teto de 1000: 0).

## Funil de selecao (Anexo C)

| Etapa | N |
|---|---:|
| Arquivos SKILL.md unicos (repo, caminho) retornados pela busca | 153048 |
| Repositorios distintos | 47501 |
| Repositorios com metadados obtidos | 48564 |
| ... nao fork / nao mirror | 48564 |
| ... linguagem principal Python | 26958 |
| ... com >=1 SKILL.md com indicio de teste (triagem, pre-codebook) | 15275 |
| ... t0 identificado | 26259 |
| ... t0 diferente do commit inicial | 19489 |
| ... janela pos completa ate a coleta (C=0d) | 12454 |
| ... >= 20 commits em cada janela e nao arquivado | 5685 |
| ... sem sinal de colecao/catalogo de skills (verificar manualmente) | 5151 |

## M1 preliminar

Repositorios Python com SKILL.md com indicio de teste: **15275** (triagem por palavra-chave; o M1 final depende do codebook).

Pre-elegiveis para G2: **5151** (regra de contingencia: N >= 30 para analise confirmatoria).

## M3 preliminar: t0 por mes

| Mes | Repositorios |
|---|---:|
| 2023-01 | 1 |
| 2023-02 | 1 |
| 2025-09 | 1 |
| 2025-10 | 75 |
| 2025-11 | 122 |
| 2025-12 | 220 |
| 2026-01 | 673 |
| 2026-02 | 1349 |
| 2026-03 | 2025 |
| 2026-04 | 2183 |
| 2026-05 | 2194 |
| 2026-06 | 2259 |
| 2026-07 | 2472 |
| 2026-08 | 2339 |
| 2026-09 | 2666 |
| 2026-10 | 3557 |
| 2026-11 | 3391 |
| 2026-12 | 731 |

## Onde as skills ficam (pasta raiz)

| Pasta | SKILL.md |
|---|---:|
| `.claude/skills` | 14585 |
| `skills` | 10572 |
| `.agents/skills` | 9086 |
| `(raiz)` | 2835 |
| `.github/skills` | 1722 |
| `.agent/skills` | 1173 |
| `.cursor/skills` | 1122 |
| `.opencode/skills` | 940 |
| `data` | 628 |
| `.codex/skills` | 618 |
| `skills/software-development` | 605 |
| `testing` | 471 |
| `development` | 470 |
| `other` | 312 |
| `.gemini/skills` | 255 |

## Termos de teste na descricao (triagem)

| Termo | Skills |
|---|---:|
| test | 18786 |
| tests | 17682 |
| testing | 11106 |
| pytest | 8199 |
| coverage | 5137 |
| tdd | 3993 |
| fixtures | 2474 |
| e2e | 2003 |
| end-to-end | 1552 |
| qa | 1476 |
| playwright | 858 |
| fixture | 742 |
| mutation | 497 |
| hypothesis | 340 |
| end to end | 335 |
| unittest | 231 |
| selenium | 164 |
