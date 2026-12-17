#!/usr/bin/env bash
# Fetch ONLY the per-paper metadata (formalization.yaml) and README.md files of the
# google-deepmind formal-papers-* period repositories. No Lean files, no build.
#
# Downloaded content is untrusted data: nothing from it is executed. Clones go to a
# local staging dir, then only the metadata files
# are copied into downloads-untrusted/ under the output folder as a tarball + tree.
#
# Usage: bash fetch_metadata.sh <staging_dir> <out_dir>
set -euo pipefail
STAGE="${1:?staging dir}"
OUT="${2:?output dir}"
mkdir -p "$STAGE" "$OUT"

REPOS=(pre1500 1500s 1600s 1700s 1800s 1900s 1910s 1920s 1930s 1940s 1950s 1960s 1970s 1980s 1990s
       2000 2001 2002 2003 2004 2005 2006 2007 2008 2009 2010 2011 2012 2013 2014 2015 2016 2017
       2018 2019 2020 2021 2022 2023 2024 2025 2026)

fetch_one() {
  local p="$1" d="$STAGE/formal-papers-$1"
  if [ ! -d "$d/.git" ]; then
    git -c core.hooksPath=/dev/null clone -q --filter=blob:none --no-checkout --sparse \
      "https://github.com/google-deepmind/formal-papers-$p" "$d"
  fi
  git -C "$d" -c core.hooksPath=/dev/null sparse-checkout set --no-cone \
      'formalization.yaml' 'README.md' '/LICENSE'
  git -C "$d" -c core.hooksPath=/dev/null checkout -q main
  echo "$p $(git -C "$d" rev-parse HEAD) $(git -C "$d" log -1 --format=%cI)"
}
export -f fetch_one
export STAGE

printf '%s\n' "${REPOS[@]}" | xargs -P 6 -I{} bash -c 'fetch_one {}' > "$OUT/repo_heads.txt"
sort -o "$OUT/repo_heads.txt" "$OUT/repo_heads.txt"
# Copy metadata only into the durable output folder as one archive (single-stream write).
( cd "$STAGE" && tar --force-local --exclude='.git' -czf "$OUT/formal-papers-metadata.tar.gz" formal-papers-* )
echo "done: $(wc -l < "$OUT/repo_heads.txt") repos"
