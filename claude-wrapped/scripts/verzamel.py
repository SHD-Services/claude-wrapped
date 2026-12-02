#!/usr/bin/env python3
"""Verzamelt lokaal de cijfers voor je Claude Wrapped. Alleen standaard Python, er gaat niets het internet op.
Bronnen: Claude Code-sessies (~/.claude/projects) en git-commits in je eigen repo's. Uitvoer: wrapped-stats.json."""
import json, os, glob, subprocess, datetime, collections, sys

HOME = os.path.expanduser("~")
JAAR = datetime.date.today().year
UIT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.getcwd(), "wrapped-stats.json")

def lokaal(ts):
    return datetime.datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone()

# 1. Claude Code
momenten = []          # (tijd, project, is_mens)
sessies = set()
for f in glob.glob(os.path.join(HOME, ".claude", "projects", "*", "*.jsonl")):
    cwd_nu = ""
    for regel in open(f, errors="ignore"):
        try:
            d = json.loads(regel)
        except Exception:
            continue
        ts = d.get("timestamp")
        if not ts or d.get("isSidechain"):
            continue
        try:
            t = lokaal(ts)
        except Exception:
            continue
        if t.year != JAAR:
            continue
        cwd_nu = d.get("cwd") or cwd_nu
        proj = os.path.basename(cwd_nu) or "overig"
        mens = False
        if d.get("type") == "user" and not d.get("isMeta"):
            c = d.get("message", {}).get("content")
            tekst = c if isinstance(c, str) else " ".join(x.get("text", "") for x in c if isinstance(x, dict) and x.get("type") == "text") if isinstance(c, list) else ""
            mens = bool(tekst.strip()) and not tekst.strip().startswith("<")
        momenten.append((t, proj, mens))
        sessies.add(f)
momenten.sort(key=lambda x: x[0])
uren = 0.0
uren_proj = collections.Counter()
for (a, _, _), (b, proj, _) in zip(momenten, momenten[1:]):
    gat = (b - a).total_seconds()
    if 0 < gat <= 600:            # binnen 10 minuten = je was bezig
        uren += gat / 3600
        uren_proj[proj] += gat / 3600
mens = [m for m in momenten if m[2]]
per_maand = collections.Counter(t.strftime("%Y-%m") for t, _, _ in mens)
DAGEN = ["maandag", "dinsdag", "woensdag", "donderdag", "vrijdag", "zaterdag", "zondag"]
per_dag = collections.Counter(DAGEN[t.weekday()] for t, _, _ in mens)
per_datum = collections.Counter(t.date().isoformat() for t, _, _ in mens)
nacht = sum(1 for t, _, _ in mens if t.hour >= 23 or t.hour < 5)
weekend = sum(1 for t, _, _ in mens if t.weekday() >= 5)
laatste = max((t for t, _, _ in mens if t.hour < 5), default=None, key=lambda t: t.hour * 60 + t.minute)
eerste = mens[0][0] if mens else None

# 2. git
def zoek_repos(start, diepte=4):
    overslaan = {"Library", "node_modules", ".Trash", ".cache", "Applications", ".npm", ".venv", "venv"}
    for wortel, mappen, _ in os.walk(start):
        if wortel[len(start):].count(os.sep) >= diepte:
            mappen[:] = []
            continue
        if ".git" in mappen:
            yield wortel
            mappen[:] = []
            continue
        mappen[:] = [m for m in mappen if m not in overslaan and not m.startswith(".")]

def git(*args, cwd=None):
    try:
        return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, timeout=30).stdout.strip()
    except Exception:
        return ""

mails = {git("config", "--global", "user.email").lower()} - {""}
naam = git("config", "--global", "user.name")
commits = collections.Counter(); gezien = set(); commit_maand = collections.Counter()
for repo in zoek_repos(HOME):
    mails_repo = mails | ({git("config", "user.email", cwd=repo).lower()} - {""})
    log = git("log", "--all", f"--since={JAAR}-01-01", "--format=%H\t%ae\t%at", cwd=repo)
    for l in log.splitlines():
        try:
            h, ae, at = l.split("\t")
        except ValueError:
            continue
        if h in gezien or ae.lower() not in mails_repo:
            continue
        gezien.add(h)
        commits[os.path.basename(repo)] += 1
        commit_maand[datetime.datetime.fromtimestamp(int(at)).strftime("%Y-%m")] += 1

stats = {
    "jaar": JAAR,
    "naam": naam,
    "claude_code": {
        "uren": round(uren),
        "sessies": len(sessies),
        "berichten": len(mens),
        "eerste_bericht": eerste.date().isoformat() if eerste else None,
        "actieve_dagen": len(per_datum),
        "drukste_maand": per_maand.most_common(1)[0] if per_maand else None,
        "drukste_dag": per_datum.most_common(1)[0] if per_datum else None,
        "favoriete_weekdag": per_dag.most_common(1)[0][0] if per_dag else None,
        "nacht_procent": round(100 * nacht / len(mens)) if mens else 0,
        "weekend_procent": round(100 * weekend / len(mens)) if mens else 0,
        "laatste_tijdstip": laatste.strftime("%H:%M") if laatste else None,
        "top_projecten": [(p, round(u)) for p, u in uren_proj.most_common(5)],
        "let_op": "Claude Code bewaart sessies standaard 30 dagen, dus dit is meestal alleen de laatste maand(en).",
    },
    "git": {
        "commits": sum(commits.values()),
        "repos": len(commits),
        "top_repos": commits.most_common(5),
        "drukste_maand": commit_maand.most_common(1)[0] if commit_maand else None,
    },
}
json.dump(stats, open(UIT, "w"), ensure_ascii=False, indent=2)
print(json.dumps(stats, ensure_ascii=False, indent=2))
print(f"\nOpgeslagen in {UIT}", file=sys.stderr)
