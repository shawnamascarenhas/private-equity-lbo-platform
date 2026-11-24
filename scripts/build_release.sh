#!/usr/bin/env bash
set -euo pipefail

project_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
version="$(tr -d '[:space:]' < "$project_dir/VERSION")"
release_name="lbo-investment-platform-v${version}"
dist_dir="$project_dir/dist"
release_tmp="$(mktemp -d /tmp/lbo-release.XXXXXX)"
staging_dir="$release_tmp/$release_name"

cleanup() {
  if [[ -d "$release_tmp" ]]; then
    find "$release_tmp" -depth -delete
  fi
}
trap cleanup EXIT

mkdir -p "$dist_dir" "$staging_dir"

rsync -a \
  --exclude '.git/' \
  --exclude '.venv/' \
  --exclude 'node_modules' \
  --exclude 'dist/' \
  --exclude '__pycache__/' \
  --exclude '*.pyc' \
  --exclude '*.pyo' \
  --exclude '*.egg-info/' \
  --exclude '.DS_Store' \
  --exclude 'outputs/**/previews/' \
  --exclude 'outputs/**/*.inspect.ndjson' \
  "$project_dir/" "$staging_dir/"

(
  cd "$staging_dir"
  find . -type f ! -name 'MANIFEST.sha256' -print0 \
    | sort -z \
    | xargs -0 shasum -a 256 > MANIFEST.sha256
)

archive_path="$dist_dir/${release_name}.zip"
checksum_path="$archive_path.sha256"

(
  cd "$release_tmp"
  zip -q -r "$archive_path" "$release_name"
)

(
  cd "$dist_dir"
  shasum -a 256 "$(basename "$archive_path")" > "$(basename "$checksum_path")"
)

echo "Created $archive_path"
echo "Created $checksum_path"
