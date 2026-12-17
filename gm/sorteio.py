"""Sorteio da amostra da rodada 2 de calibracao do codebook (Anexo A).

Populacao: SKILL.md dos repositorios pre-elegiveis sem sinal de catalogo (mesma regra do
report.py), com t0 identificado, arquivo baixado e cabecalho de metadados. Exclui as skills
da rodada 1 e os repositorios delas. Estratos pela triagem por palavra-chave (test_hint),
sorteio aleatorio simples com semente fixa, no maximo uma skill por repositorio. A versao
classificada e a de t0: o nome e a descricao vem do arquivo no commit de t0, e uma skill
sem cabecalho nessa versao e descartada (registrada em rodada2_descartes.csv).

Uso: python -m gm.sorteio
"""
from __future__ import annotations

import random

from .common import DATA, parse_frontmatter, read_csv, write_csv
from .gh import GitHub, log

SEED = 20261212
STRATA = [("A_com_indicio", "True", 14), ("B_sem_indicio", "False", 6)]
FIRST_ID = 113  # rodada 1 usou S001..S112
OUT_DIR = DATA / "calibracao"


def population() -> list[dict]:
    repos = {r["repo"]: r for r in read_csv(DATA / "repos.csv")}
    collection = {
        r for r, m in repos.items()
        if int(m.get("n_skill_files_found") or 0) >= 10 or "skill" in r.split("/")[1].lower()
    }
    eligible = {
        a["repo"] for a in read_csv(DATA / "adoption.csv")
        if a["status"] == "ok" and a["eligible_prescreen"] == "True" and a["repo"] not in collection
    }
    t0 = {(r["repo"], r["path"]): r for r in read_csv(DATA / "skill_t0.csv") if r["status"] == "ok"}
    r1 = read_csv(OUT_DIR / "rodada1_skills.csv")
    r1_repos = {r["repo"] for r in r1}
    log(f"{len(eligible)} repositorios pre-elegiveis sem sinal de catalogo; "
        f"excluidos {len(r1_repos)} repositorios da rodada 1")
    pool = []
    for s in read_csv(DATA / "skills.csv"):
        key = (s["repo"], s["path"])
        if (s["repo"] in eligible and s["repo"] not in r1_repos and key in t0
                and s["fetched"] == "True" and s["has_frontmatter"] == "True"):
            pool.append({**s, **t0[key]})
    return sorted(pool, key=lambda s: (s["repo"], s["path"]))


def run() -> None:
    gh = GitHub()
    rng = random.Random(SEED)
    pool = population()
    used: set[str] = set()
    chosen, dropped = [], []
    for stratum, hint, n in STRATA:
        items = [s for s in pool if s["test_hint"] == hint]
        log(f"{stratum}: {len(items)} skills na populacao; sorteando {n}")
        rng.shuffle(items)
        got = 0
        for s in items:
            if got == n:
                break
            if s["repo"] in used:
                continue
            fm = parse_frontmatter(gh.raw_file(s["repo"], s["t0_sha"], s["path"]) or "")
            if not fm.get("name") or not fm.get("description"):
                dropped.append({"estrato": stratum, "repo": s["repo"], "path": s["path"],
                                "motivo": "sem nome ou descricao na versao de t0"})
                continue
            used.add(s["repo"])
            got += 1
            chosen.append({
                "estrato": stratum,
                "repo": s["repo"],
                "path": s["path"],
                "skill_name": fm["name"],
                "description": " ".join(fm["description"].split())[:1000],
                "permalink": s["permalink"],
                "t0": s["t0"],
                "test_hint": s["test_hint"],
                "test_terms": s["test_terms"],
            })
        if got < n:
            raise SystemExit(f"{stratum}: so {got} de {n} skills validas")
    rng.shuffle(chosen)  # ordem das abas sem agrupar por estrato
    rows = [{"id_skill": f"S{FIRST_ID + i:03d}", "lote": "R2", **c} for i, c in enumerate(chosen)]
    write_csv(OUT_DIR / "rodada2_amostra.csv", rows)
    write_csv(OUT_DIR / "rodada2_descartes.csv", dropped, ["estrato", "repo", "path", "motivo"])
    log(f"gravado {OUT_DIR / 'rodada2_amostra.csv'}: {len(rows)} skills, semente {SEED}, "
        f"{len(dropped)} descartadas")


if __name__ == "__main__":
    run()
