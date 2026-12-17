#!/usr/bin/env bash
# Re-measure the collection as it stood at past moments, by checking out (sparse: metadata and
# READMEs only) the last commit of each period repo at or before each cutoff, running
# measure.py, then returning every repo to main. Nothing from the repos is executed.
#
# Usage: bash measure_snapshots.sh <staging_dir> <results_dir>
set -euo pipefail
STAGE="${1:?staging dir}"
RES="${2:?results dir}"
HERE="$(cd "$(dirname "$0")" && pwd)"

# label=cutoff (UTC). Chosen from timeline-total.csv:
#   peak of surviving history; the 25,051 state; after the 2026-12-07 README rewording.
SNAPS=(
  "peak-2026-12-05T2018Z=2026-12-05T20:17:59Z"
  "c25051-2026-12-05T2210Z=2026-12-05T22:09:36Z"
  "post-reword-2026-12-07T2359Z=2026-12-07T23:59:59Z"
)

for s in "${SNAPS[@]}"; do
  label="${s%%=*}"; cutoff="${s#*=}"
  for d in "$STAGE"/formal-papers-*; do
    sha=$(git -C "$d" rev-list -1 --before="$cutoff" main || true)
    if [ -z "$sha" ]; then echo "no commit before $cutoff in $d" >&2; exit 2; fi
    git -C "$d" -c core.hooksPath=/dev/null checkout -q --detach "$sha"
  done
  python -I "$HERE/measure.py" "$STAGE" "$label" "$RES"
done
for d in "$STAGE"/formal-papers-*; do git -C "$d" -c core.hooksPath=/dev/null checkout -q main; done
echo "all repos back on main"
