"""
Automated GitHub Profile Telemetry Updater (runs inside GitHub Actions).
Fetches public repository sizes and exact language bytes for REPO_OWNER,
updates data/repos_snapshot.json, and regenerates animated SVGs.
"""

import os
import json
import urllib.request
from datetime import datetime, timezone
import generate_svgs


def gh_get(url, token):
    headers = {"User-Agent": "skyhide-profile-updater", "Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main():
    owner = os.environ.get("GITHUB_REPOSITORY_OWNER") or "kingsareliveee"
    token = os.environ.get("GITHUB_TOKEN", "")
    repos_raw = gh_get(f"https://api.github.com/users/{owner}/repos?per_page=100&type=owner&sort=pushed", token)

    lang_totals = {}
    repo_items = []
    public_count = 0
    for r in repos_raw:
        if r.get("name", "").lower() == owner.lower() or r.get("fork"):
            continue
        public_count += 1
        langs = gh_get(r["languages_url"], token)
        for k, v in langs.items():
            lang_totals[k] = lang_totals.get(k, 0) + int(v)
        if r.get("size", 0) > 0:
            repo_items.append({
                "name": r["name"],
                "primary": r.get("language") or "Other",
                "sizeKB": int(r.get("size", 0)),
                "pushed": (r.get("pushed_at") or "")[:10],
                "category": (r.get("topics") or [r.get("language") or "Project"])[0],
            })

    snap = {
        "username": owner,
        "displayName": "Skyhide",
        "generatedDate": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "publicReposCount": public_count,
        "languagesBytes": dict(sorted(lang_totals.items(), key=lambda kv: -kv[1])),
        "repos": repo_items,
    }
    snap_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "repos_snapshot.json")
    os.makedirs(os.path.dirname(snap_path), exist_ok=True)
    with open(snap_path, "w", encoding="utf-8") as f:
        json.dump(snap, f, indent=2)

    generate_svgs.main()
    print(f"[UPDATED] {owner}: {public_count} public repos, {len(lang_totals)} languages.")


if __name__ == "__main__":
    main()
