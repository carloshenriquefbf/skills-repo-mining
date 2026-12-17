"""Etapa 4: data de adocao (t0) e triagem de elegibilidade pela API.

t0 por repositorio = data (committer) do commit mais antigo, no ramo padrao,
que toca o caminho de um SKILL.md com indicio de teste; o t0 do repositorio e
o minimo entre esses caminhos.

t0 por skill (data/skill_t0.csv): o mesmo commit mais antigo, calculado para
TODO SKILL.md dos repositorios candidatos, com ou sem indicio de teste. O
codebook (Anexo A.2) classifica a versao de t0 de cada skill; o permalink
aponta para essa versao.

Limitacoes conhecidas desta triagem (resolvidas na extracao por clone, semana 2):
- `commits?path=` nao segue renomeacoes: se a skill foi movida, t0 = data da
  chegada ao caminho atual.
- as contagens de commits nas janelas incluem merges e bots.
"""
from __future__ import annotations

import datetime as dt
import urllib.parse

from .common import DATA, append_jsonl, config, read_csv, read_jsonl, write_csv
from .gh import GitHub, GitHubError, log
from .skills import candidate_repos

OUT = DATA / "adoption.csv"
SKILL_OUT = DATA / "skill_t0.csv"
CHECKPOINT = DATA / "checkpoints" / "adoption.jsonl"


def _iso(d: dt.datetime) -> str:
    return d.strftime("%Y-%m-%dT%H:%M:%SZ")


def _parse(s: str) -> dt.datetime:
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def _commit_info(c: dict) -> tuple[str, str, str]:
    return c["sha"], c["commit"]["committer"]["date"], c["commit"]["author"]["date"]


def run(gh: GitHub, all_skills: bool = False) -> None:
    cfg = config()
    win = dt.timedelta(days=cfg["windows"]["window_days"])
    grace = dt.timedelta(days=cfg["windows"]["grace_days"])
    min_commits = cfg["filters"]["min_commits_per_window"]
    now = dt.datetime.now(dt.timezone.utc)

    repos = candidate_repos()
    skills_by_repo: dict[str, list[dict]] = {}
    for s in read_csv(DATA / "skills.csv"):
        skills_by_repo.setdefault(s["repo"], []).append(s)
    # repo-level t0 (unchanged): only skills with test_hint, or all with --all
    by_repo = {
        repo: [s["path"] for s in ss if all_skills or s["test_hint"] == "True"]
        for repo, ss in skills_by_repo.items()
    }
    by_repo = {repo: paths for repo, paths in by_repo.items() if paths}
    n_skills = sum(len(ss) for ss in skills_by_repo.values())
    log(f"{len(by_repo)} repositorios para extrair t0; "
        f"t0 por skill de {n_skills} SKILL.md em {len(skills_by_repo)} repositorios")

    # Checkpoint: one line per finished repo (adoption row + per-skill rows), so a
    # rerun skips it. Repos with an API error are not checkpointed and are retried.
    # A repo is redone if its skills (or the --all choice) changed since.
    def key(repo: str) -> list:
        return [all_skills] + sorted([s["path"], s["test_hint"]] for s in skills_by_repo[repo])

    results: dict[str, tuple[dict | None, list[dict]]] = {}
    for c in read_jsonl(CHECKPOINT):
        if c["repo"] in skills_by_repo and c["key"] == key(c["repo"]):
            results[c["repo"]] = (c["row"], c["skills"])
    todo = sorted(r for r in skills_by_repo if r not in results)
    log(f"{len(results)} repositorios ja no checkpoint; {len(todo)} a processar")

    ctx = (win, grace, min_commits, now)
    for n, repo in enumerate(todo, 1):
        row, skill_rows = _process(gh, repo, skills_by_repo[repo], by_repo.get(repo), repos[repo], ctx)
        results[repo] = (row, skill_rows)
        statuses = [r["status"] for r in skill_rows] + ([row["status"]] if row else [])
        if not any(s.startswith("error_") for s in statuses):
            append_jsonl(CHECKPOINT, [{"repo": repo, "key": key(repo), "row": row, "skills": skill_rows}])
        if n % 25 == 0:
            log(f"{n}/{len(todo)}")

    rows = [results[r][0] for r in sorted(results) if results[r][0] is not None]
    skill_rows = [s for r in sorted(results) for s in results[r][1]]
    write_csv(OUT, rows, fields=FIELDS)
    log(f"gravado {OUT}")
    write_csv(SKILL_OUT, skill_rows, fields=SKILL_FIELDS)
    log(f"gravado {SKILL_OUT}")


def _process(gh: GitHub, repo: str, skills: list[dict], paths: list[str] | None,
             meta: dict, ctx: tuple) -> tuple[dict | None, list[dict]]:
    """Per-skill t0 for every skill; repo-level t0 and windows if `paths`.

    A network give-up (GitHubError status 0) is re-raised: the step stops and
    can be resumed, instead of marking every remaining repo as an error.
    """
    win, grace, min_commits, now = ctx
    branch = meta["default_branch"]
    base = f"/repos/{repo}/commits"

    # t0 per skill: oldest commit on the default branch touching each SKILL.md
    skill_rows = []
    first_of: dict[str, tuple | GitHubError | None] = {}
    for s in skills:
        p = s["path"]
        srow = {"repo": repo, "path": p, "test_hint": s["test_hint"]}
        try:
            c = gh.oldest(base, {"sha": branch, "path": p})
        except GitHubError as e:
            if e.status == 0:
                raise
            first_of[p] = e
            skill_rows.append({**srow, "status": f"error_{e.status}"})
            log(f"{repo}:{p}: {e}")
            continue
        if c is None:
            first_of[p] = None
            skill_rows.append({**srow, "status": "t0_not_found"})
            continue
        first_of[p] = _commit_info(c)
        sha, date, author_date = first_of[p]
        skill_rows.append({
            **srow, "status": "ok", "t0_sha": sha, "t0": date, "t0_author_date": author_date,
            "permalink": f"https://github.com/{repo}/blob/{sha}/{urllib.parse.quote(p)}",
        })

    if not paths:
        return None, skill_rows
    row = {"repo": repo, "default_branch": branch, "n_test_skills": len(paths)}
    errors = [first_of[p] for p in paths if isinstance(first_of[p], GitHubError)]
    if errors:  # as before: an API error on a selected path marks the repo
        return {**row, "status": f"error_{errors[0].status}"}, skill_rows
    firsts = [(*first_of[p], p) for p in paths if first_of[p]]
    if not firsts:
        return {**row, "status": "t0_not_found"}, skill_rows
    try:
        sha, t0s, t0_author, t0_path = min(firsts, key=lambda x: x[1])
        init = gh.oldest(base, {"sha": branch})
        t0 = _parse(t0s)
        pre = gh.count(base, {"sha": branch, "since": _iso(t0 - win), "until": _iso(t0)})
        post_start, post_end = t0 + grace, t0 + grace + win
        post = gh.count(base, {"sha": branch, "since": _iso(post_start), "until": _iso(post_end)})
    except GitHubError as e:
        if e.status == 0:
            raise
        log(f"{repo}: {e}")
        return {**row, "status": f"error_{e.status}"}, skill_rows

    post_complete = post_end <= now
    t0_is_initial = init is not None and init["sha"] == sha
    row.update({
            "status": "ok",
        "t0": t0s,
        "t0_author_date": t0_author,
        "t0_sha": sha,
        "t0_path": t0_path,
        "repo_first_commit": init["commit"]["committer"]["date"] if init else "",
        "t0_is_initial_commit": t0_is_initial,
        "days_history_before_t0": (t0 - _parse(init["commit"]["committer"]["date"])).days if init else "",
        "commits_pre": pre,
        "commits_post": post,
        "post_window_end": _iso(post_end),
        "post_window_complete": post_complete,
        "is_archived": meta["is_archived"],
        "eligible_prescreen": (
            pre >= min_commits and post >= min_commits and post_complete
            and not t0_is_initial and meta["is_archived"] != "True"
        ),
    })
    return row, skill_rows


SKILL_FIELDS = ["repo", "path", "test_hint", "status", "t0_sha", "t0", "t0_author_date", "permalink"]


FIELDS = [
    "repo", "status", "default_branch", "n_test_skills", "t0", "t0_author_date", "t0_sha",
    "t0_path", "repo_first_commit", "t0_is_initial_commit", "days_history_before_t0",
    "commits_pre", "commits_post", "post_window_end", "post_window_complete", "is_archived",
    "eligible_prescreen",
]
