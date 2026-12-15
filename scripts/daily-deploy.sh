#!/bin/bash
# Daily rebuild and deploy of morgenruf.dev, run by launchd on Anmol's Mac
# (~/Library/LaunchAgents/dev.morgenruf.website-daily.plist).
#
# Pulls new Soro posts, rebuilds the generated pages (sitemap, blog index,
# changelog) and deploys.
# Deploys use the local Netlify CLI login; there is no token in GitHub on
# purpose.
#
# It works in its own worktree on origin/main, never in the checkout you edit,
# so a branch you have open is never built or deployed by accident.
set -euo pipefail

# ~/.gitconfig links into Dropbox, which macOS will not let a launchd job read.
# The commit identity comes from the repo config instead.
export GIT_CONFIG_GLOBAL=/dev/null

REPO="$(cd "$(dirname "$0")/.." && pwd)"
WT="$REPO/../.website-daily"
SITE_ID=a5b5a6ad-f21a-4909-8841-f564c5e50d9a
NETLIFY_CLI=netlify-cli@27.23.1

git -C "$REPO" fetch -q origin main
[ -d "$WT" ] || git -C "$REPO" worktree add -q --detach "$WT" origin/main
cd "$WT"
git checkout -q -f --detach origin/main
git clean -q -fd

uv run --with pillow python scripts/site/build.py | tee "$WT/.build.log"
if grep -q "fetch failed" "$WT/.build.log"; then
  echo "Soro fetch failed: new posts are missing. Check scripts/site/soro_posts.py." >&2
  exit 1
fi
rm -f "$WT/.build.log"

git add -A
if ! git diff --cached --quiet; then
  git commit -q -m "chore(site): daily rebuild"
  git push -q origin HEAD:main
fi

# --no-build: the pages are built above. A local Netlify build also installs
# the Lighthouse plugin from the Netlify app, and a bad npm cache entry for it
# failed every deploy from 2026-12-11. Lighthouse runs in GitHub CI instead.
NETLIFY_SITE_ID=$SITE_ID npx -y "$NETLIFY_CLI" deploy --prod --no-build --dir . --message "daily $(git rev-parse --short HEAD)"
