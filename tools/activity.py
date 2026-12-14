"""Snapshot the repository's live activity into docs/activity.json.

The GitHub API allows 60 requests/hour unauthenticated, so the page must not poll it
directly: a scheduled Action runs this script with a token (5000/hour) every 15 minutes
and commits the snapshot; the page then polls the static JSON every 30 s.

Usage: GITHUB_TOKEN=... python tools/activity.py [--repo owner/name]
Writes docs/activity.json (relative to the repo root, or --out).
No change to the file when only the timestamp would differ.
"""
import json
import os
import sys
import urllib.request
from datetime import datetime, timezone
from collections import Counter

REPO = "bahira/experiments"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "activity.json")


def get(url):
    req = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "experiments-activity",
        **({"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"]} if os.environ.get("GITHUB_TOKEN") else {}),
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def build(repo):
    api = f"https://api.github.com/repos/{repo}"
    meta = get(api)
    commits = get(f"{api}/commits?per_page=50")
    runs = get(f"{api}/actions/runs?per_page=8")
    issues = get(f"{api}/issues?state=all&per_page=15")
    milestones = get(f"{api}/milestones?state=all")

    days = Counter(c["commit"]["author"]["date"][:10] for c in commits)
    now = datetime.now(timezone.utc)
    commit_days = []
    for i in range(13, -1, -1):
        d = datetime.fromtimestamp(now.timestamp() - i * 86400, timezone.utc).strftime("%Y-%m-%d")
        commit_days.append({"day": d, "n": days.get(d, 0)})

    runs = [{
        "workflow": r["name"], "status": r["status"], "conclusion": r["conclusion"],
        "started": r["created_at"], "url": r["html_url"],
        "seconds": None if r["run_started_at"] is None or r["status"] != "completed" else
        int((datetime.fromisoformat(r["updated_at"].replace("Z", "+00:00"))
             - datetime.fromisoformat(r["run_started_at"].replace("Z", "+00:00"))).total_seconds()),
    } for r in runs["workflow_runs"]]

    issues = [{
        "number": i["number"], "title": i["title"], "state": i["state"],
        "kind": "pr" if "pull_request" in i else "issue", "updated": i["updated_at"],
        "milestone": (i.get("milestone") or {}).get("title"),
        "url": i["html_url"],
    } for i in issues if "pull_request" not in i]

    return {
        "generated_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "repo": {"stars": meta["stargazers_count"], "forks": meta["forks_count"],
                 "open_issues": meta["open_issues_count"], "pushed_at": meta["pushed_at"],
                 "url": meta["html_url"]},
        "commits": [{"sha": c["sha"][:7], "msg": c["commit"]["message"].split("\n")[0],
                     "date": c["commit"]["author"]["date"], "author": c["commit"]["author"]["name"]}
                    for c in commits[:10]],
        "commit_days": commit_days,
        "runs": runs,
        "issues": issues,
        "milestones": [{"title": m["title"], "open": m["open_issues"], "closed": m["closed_issues"],
                        "state": m["state"], "url": m["html_url"]} for m in milestones],
    }


def strip_ts(d):
    return {k: v for k, v in d.items() if k != "generated_at"}


def main():
    args = sys.argv[1:]
    repo = args[args.index("--repo") + 1] if "--repo" in args else REPO
    out = args[args.index("--out") + 1] if "--out" in args else OUT
    data = build(repo)
    old = None
    if os.path.exists(out):
        with open(out, encoding="utf-8") as f:
            old = json.load(f)
    if old is not None and strip_ts(old) == strip_ts(data):
        print("activity: no change")
        return
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
        f.write("\n")
    print(f"activity: wrote {out} ({len(data['commits'])} commits, {len(data['runs'])} runs, "
          f"{len(data['milestones'])} milestones)")


if __name__ == "__main__":
    main()
