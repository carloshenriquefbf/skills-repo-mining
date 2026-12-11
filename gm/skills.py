"""Etapa 3: baixa o conteudo dos SKILL.md dos repositorios candidatos e faz a
triagem por palavra-chave (apoio ao codebook; nao e a classificacao final)."""
from __future__ import annotations

import os
import re
from concurrent.futures import ThreadPoolExecutor, as_completed

from .common import DATA, RAW_DIR, ROOT, config, parse_frontmatter, read_csv, read_jsonl, skills_root, write_csv
from .gh import GitHub, log

OUT = DATA / "skills.csv"
CONTENT_DIR = DATA / "skills"
# downloads simultaneos: cada um e ~0,7 s de latencia (raw.githubusercontent.com,
# sem cota da API); em sequencia, ~87 mil arquivos levariam ~17 h
WORKERS = 8


def candidate_repos() -> dict[str, dict]:
    """Repos that pass the API-level filters of 5.3.1 (language, fork, archived)."""
    out = {}
    for r in read_csv(DATA / "repos.csv"):
        if r["status"] != "ok" or r["is_target_language"] != "True":
            continue
        if r["is_fork"] == "True" or r["is_mirror"] == "True":
            continue
        out[r["repo"]] = r
    return out


def _skill_row(gh: GitHub, rx: re.Pattern, repo: str, path: str, f: dict, meta: dict) -> dict:
    local = CONTENT_DIR / repo.replace("/", "__") / path
    if local.exists():
        text = local.read_text(errors="replace")
    else:
        text = gh.raw_file(repo, meta["default_branch"], path)
        if text is not None:
            local.parent.mkdir(parents=True, exist_ok=True)
            # write then rename: an interrupted run never leaves a truncated copy that a rerun would reuse
            tmp = local.with_name(local.name + ".part")
            tmp.write_text(text)
            os.replace(tmp, local)
    fm = parse_frontmatter(text or "")
    name, desc = fm.get("name", ""), fm.get("description", "")
    hits = sorted({m.group(0).lower() for m in rx.finditer(f"{name} {desc}")})
    hits_body = sorted({m.group(0).lower() for m in rx.finditer(text or "")})
    return {
        "repo": repo,
        "path": path,
        "skills_root": skills_root(path),
        "fetched": text is not None,
        "has_frontmatter": bool(fm),
        "skill_name": name,
        "description": desc.replace("\n", " ")[:500],
        "test_hint": bool(hits),
        "test_terms": ";".join(hits),
        "test_terms_body": ";".join(hits_body[:15]),
        "html_url": f["html_url"],
        "local_file": str(local.relative_to(ROOT)) if text is not None else "",
    }


def run(gh: GitHub) -> None:
    rx = re.compile(config()["screening"]["test_regex"])
    repos = candidate_repos()
    files = {}
    for f in read_jsonl(RAW_DIR / "skill_files.jsonl"):
        if f["name"] == "SKILL.md" and f["repo"] in repos:
            files[(f["repo"], f["path"])] = f
    log(f"{len(files)} SKILL.md em {len(repos)} repositorios candidatos")

    items = sorted(files.items())
    rows: list[dict | None] = [None] * len(items)
    log(f"{WORKERS} downloads em paralelo")
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        futures = {
            pool.submit(_skill_row, gh, rx, repo, path, f, repos[repo]): i
            for i, ((repo, path), f) in enumerate(items)
        }
        try:
            for n, fut in enumerate(as_completed(futures), 1):
                rows[futures[fut]] = fut.result()  # same order as the sequential version
                if n % 100 == 0:
                    log(f"{n}/{len(items)}")
        except BaseException:
            # a failed download stops the step, as before; files already saved are reused on rerun
            pool.shutdown(wait=False, cancel_futures=True)
            raise
    write_csv(OUT, rows)
    log(f"gravado {OUT}: {sum(r['test_hint'] for r in rows)} skills com indicio de teste")
