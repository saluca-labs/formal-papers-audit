"""Measure the google-deepmind formal-papers-* metadata.

Reads ONLY formalization.yaml and README.md files from a checked-out staging tree of the
period repositories (see fetch_metadata.sh). Downloaded content is untrusted data: it is
parsed with yaml.safe_load and regexes, never executed. Run with `python -I`.

Usage:
  python -I measure.py <staging_root> <label> <out_dir>

Writes:
  <out_dir>/papers-<label>.csv      one row per formalized work
  <out_dir>/summary-<label>.json    aggregate counts
"""
import collections
import csv
import json
import os
import re
import sys

import yaml

STANDARD_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}

REFUTED_HEADING = re.compile(r"^#{1,6}\s+.*refuted\s+key\s+results?", re.I | re.M)
ANY_REFUT_HEADING = re.compile(r"^#{1,6}\s+.*\brefut", re.I | re.M)
DISCREPANCY_HEADING = re.compile(r"^#{1,6}\s+.*(discrepan|counterexample|refut)", re.I | re.M)
REFUT_WORD = re.compile(r"\brefut", re.I)


def subject_of(primary):
    """Map an arXiv category to a top-level subject. Unknown/absent stays explicit."""
    if not primary:
        return "unclassified"
    arch = primary.split(".")[0]
    if arch == "math":
        return "math"
    if arch == "cs":
        return "cs"
    if arch == "quant-ph":
        return "quant-ph"
    if arch in ("math-ph",):
        return "math-ph"
    if arch in ("stat",):
        return "stat"
    if arch in ("physics", "cond-mat", "hep-th", "hep-ph", "hep-lat", "hep-ex", "gr-qc",
                "nlin", "astro-ph", "nucl-th", "nucl-ex"):
        return "physics-other"
    if arch in ("econ", "q-bio", "q-fin", "eess"):
        return arch
    return "other:" + arch


def first(lst):
    return lst[0] if isinstance(lst, list) and lst else None


def main(root, label, out_dir):
    rows = []
    errors = []
    for repo in sorted(os.listdir(root)):
        rpath = os.path.join(root, repo)
        if not repo.startswith("formal-papers-") or not os.path.isdir(rpath):
            continue
        for dirpath, dirnames, filenames in os.walk(rpath):
            if ".git" in dirnames:
                dirnames.remove(".git")
            if "formalization.yaml" not in filenames:
                continue
            ypath = os.path.join(dirpath, "formalization.yaml")
            rel = os.path.relpath(dirpath, rpath).replace(os.sep, "/")
            try:
                with open(ypath, encoding="utf-8") as fh:
                    d = yaml.safe_load(fh) or {}
            except Exception as exc:  # malformed yaml is recorded, never defaulted
                errors.append({"repo": repo, "path": rel, "error": repr(exc)[:200]})
                continue
            readme = ""
            rp = os.path.join(dirpath, "README.md")
            if os.path.exists(rp):
                with open(rp, encoding="utf-8", errors="replace") as fh:
                    readme = fh.read()
            src = first(d.get("sources")) or {}
            auto = d.get("automation") or {}
            methods, models = [], []
            for m in auto.get("methods") or []:
                methods.append(str(m.get("method")))
                models.extend(str(x) for x in (m.get("models") or []))
            status = d.get("status") or {}
            axioms = [str(a) for a in (status.get("axioms") or [])]
            extra_axioms = [a for a in axioms if a not in STANDARD_AXIOMS]
            review = d.get("review") or {}
            cls = d.get("classification") or {}
            arxiv_cats = cls.get("arxiv") or []
            primary = arxiv_cats[0] if arxiv_cats else None
            rows.append({
                "repo": repo,
                "path": rel,
                "source_category": src.get("source_category"),
                "source_id": src.get("id"),
                "year": src.get("year"),
                "license": src.get("license"),
                "author_endorsement": src.get("author_endorsement"),
                "arxiv_version": src.get("arxiv_version"),
                "submitted_date": src.get("submitted_date"),
                "updated_date": src.get("updated_date"),
                "n_sources": len(d.get("sources") or []),
                "methods": "|".join(methods),
                "models": "|".join(models),
                "review_status": review.get("status"),
                "reviewers": "|".join(str(x) for x in (review.get("reviewers") or [])),
                "sorry_count": status.get("sorry_count"),
                "n_axioms_nonstandard": len(extra_axioms),
                "axioms_nonstandard": "|".join(extra_axioms),
                "arxiv_primary": primary,
                "subject": subject_of(primary),
                "has_refuted_key_results_heading": bool(REFUTED_HEADING.search(readme)),
                "has_any_refut_heading": bool(ANY_REFUT_HEADING.search(readme)),
                "has_discrepancy_or_counterexample_heading": bool(DISCREPANCY_HEADING.search(readme)),
                "readme_mentions_refut": bool(REFUT_WORD.search(readme)),
                "has_readme": bool(readme),
            })

    os.makedirs(out_dir, exist_ok=True)
    if rows:
        with open(os.path.join(out_dir, f"papers-{label}.csv"), "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)

    C = collections.Counter
    n = len(rows)

    def share(k):
        return round(100.0 * k / n, 2) if n else None

    def by_subject(flag):
        out = {}
        tot = C(r["subject"] for r in rows)
        hit = C(r["subject"] for r in rows if r[flag])
        for s, t in tot.most_common():
            out[s] = {"papers": t, "flagged": hit.get(s, 0),
                      "share_pct": round(100.0 * hit.get(s, 0) / t, 2)}
        return out

    papers_per_repo = C(r["repo"] for r in rows)
    repos_seen = sorted(x for x in os.listdir(root) if x.startswith("formal-papers-"))
    flagged = [r for r in rows if r["has_refuted_key_results_heading"]]
    mega = C()
    for r in rows:
        for a in filter(None, r["axioms_nonstandard"].split("|")):
            mega[a] += 1
    flagged_v_updated = [r for r in flagged if r["source_category"] == "arxiv"]
    summary = {
        "label": label,
        "papers": n,
        "yaml_parse_errors": errors,
        "repos_total": len(repos_seen),
        "repos_with_zero_papers": [x for x in repos_seen if papers_per_repo.get(x, 0) == 0],
        "papers_per_repo": dict(sorted(papers_per_repo.items())),
        "source_category": dict(C(r["source_category"] for r in rows).most_common()),
        "models": dict(C(r["models"] for r in rows).most_common()),
        "methods": dict(C(r["methods"] for r in rows).most_common()),
        "review_status": dict(C(r["review_status"] for r in rows).most_common()),
        "reviewers": dict(C(r["reviewers"] for r in rows).most_common()),
        "author_endorsement": dict(C(r["author_endorsement"] for r in rows).most_common()),
        "license": dict(C(r["license"] for r in rows).most_common()),
        "subject": dict(C(r["subject"] for r in rows).most_common()),
        "year_min": min((r["year"] for r in rows if isinstance(r["year"], int)), default=None),
        "year_max": max((r["year"] for r in rows if isinstance(r["year"], int)), default=None),
        "papers_year_ge_2020": sum(1 for r in rows if isinstance(r["year"], int) and r["year"] >= 2020),
        "papers_year_ge_2020_pct": share(sum(1 for r in rows if isinstance(r["year"], int) and r["year"] >= 2020)),
        "papers_year_lt_2004": sum(1 for r in rows if isinstance(r["year"], int) and r["year"] < 2004),
        "sorry_count_nonzero": sum(1 for r in rows if r["sorry_count"] not in (0, None)),
        "papers_with_nonstandard_axioms": sum(1 for r in rows if r["n_axioms_nonstandard"]),
        "papers_with_nonstandard_axioms_pct": share(sum(1 for r in rows if r["n_axioms_nonstandard"])),
        "top_nonstandard_axioms": dict(mega.most_common(15)),
        "flag_refuted_key_results_heading": len(flagged),
        "flag_refuted_key_results_heading_pct": share(len(flagged)),
        "flag_refuted_by_subject": by_subject("has_refuted_key_results_heading"),
        "flag_any_refut_heading": sum(1 for r in rows if r["has_any_refut_heading"]),
        "flag_discrepancy_or_counterexample_heading": sum(1 for r in rows if r["has_discrepancy_or_counterexample_heading"]),
        "flag_discrepancy_by_subject": by_subject("has_discrepancy_or_counterexample_heading"),
        "readme_mentions_refut": sum(1 for r in rows if r["readme_mentions_refut"]),
        "flagged_arxiv": len(flagged_v_updated),
        "flagged_arxiv_version_counts": dict(C(r["arxiv_version"] for r in flagged_v_updated).most_common()),
        "flagged_with_megatheorem": sum(1 for r in flagged if r["n_axioms_nonstandard"]),
    }
    with open(os.path.join(out_dir, f"summary-{label}.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2, ensure_ascii=False)
    print(json.dumps({k: summary[k] for k in ("label", "papers", "flag_refuted_key_results_heading",
                                              "flag_discrepancy_or_counterexample_heading")}))


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2], sys.argv[3])
