"""Count formalized works in every commit of every formal-papers-* period repo, from git
TREES only (no file contents are read), and reconstruct the collection total over time.

Usage:
  python -I snapshot_counts.py <staging_root> <out_dir>

Writes <out_dir>/timeline-per-commit.csv and <out_dir>/timeline-total.csv.
A work is counted as one formalization.yaml path in the tree.
"""
import csv
import os
import subprocess
import sys


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True,
                          check=True, encoding="utf-8").stdout


def main(root, out_dir):
    per_commit = []
    for repo in sorted(os.listdir(root)):
        rpath = os.path.join(root, repo)
        if not repo.startswith("formal-papers-"):
            continue
        log = git(rpath, "log", "--format=%H|%cI|%s", "main").strip().splitlines()
        for line in log:
            sha, when, subj = line.split("|", 2)
            names = git(rpath, "ls-tree", "-r", "--name-only", sha).splitlines()
            n = sum(1 for p in names if p.endswith("/formalization.yaml"))
            per_commit.append({"repo": repo, "sha": sha, "committed_utc": when,
                               "subject": subj, "works": n})
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "timeline-per-commit.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(per_commit[0].keys()))
        w.writeheader()
        w.writerows(sorted(per_commit, key=lambda r: (r["committed_utc"], r["repo"])))
    # Total at each distinct commit time: sum over repos of the latest commit at or before t.
    times = sorted({r["committed_utc"] for r in per_commit})
    repos = sorted({r["repo"] for r in per_commit})
    total_rows = []
    for t in times:
        tot, present = 0, 0
        for repo in repos:
            cands = [r for r in per_commit if r["repo"] == repo and r["committed_utc"] <= t]
            if cands:
                present += 1
                tot += max(cands, key=lambda r: r["committed_utc"])["works"]
        total_rows.append({"as_of_utc": t, "repos_present": present, "works_total": tot})
    with open(os.path.join(out_dir, "timeline-total.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["as_of_utc", "repos_present", "works_total"])
        w.writeheader()
        w.writerows(total_rows)
    peak = max(total_rows, key=lambda r: r["works_total"])
    print("peak", peak, "final", total_rows[-1])


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
