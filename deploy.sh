#!/usr/bin/env bash
# Build and push output/ to the gh-pages branch of yshao/mysite.
# Override the remote with DEPLOY_REMOTE=... ./deploy.sh
set -euo pipefail
cd "$(dirname "$0")"

python3 build.py
REMOTE="${DEPLOY_REMOTE:-git@github.com:yshao/mysite.git}"

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
if ! git clone --depth 1 --branch gh-pages "$REMOTE" "$tmp" 2>/dev/null; then
  git init -q -b gh-pages "$tmp"
  git -C "$tmp" remote add origin "$REMOTE"
fi

rsync -a --delete --exclude .git output/ "$tmp"/
if git -C "$tmp" diff --quiet && [ -z "$(git -C "$tmp" status --porcelain)" ]; then
  echo "No changes to deploy."
  exit 0
fi
git -C "$tmp" add -A
# scoped identity: this machine has no global git config; don't set one
git -C "$tmp" -c user.name="Beanbean" -c user.email="beanbeandev@gmail.com" \
  commit -m "Site deploy $(date -u +%Y-%m-%dT%H:%M:%SZ)"
git -C "$tmp" push -u origin gh-pages
echo "Deployed to gh-pages ($(date -u +%H:%M:%SZ))"
