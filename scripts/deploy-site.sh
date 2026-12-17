#!/bin/zsh
# Export the site files as of the last commit (HEAD) into .site-dist and deploy
# them to Cloudflare (Worker bob-site, served at bob.gistory.work;
# bob.vehicledesign.studio redirects). Only committed content ships: edits in
# the working tree, staged or not, and untracked files stay local.
set -eu
cd "${0:A:h}/.."
rm -rf .site-dist && mkdir .site-dist
git archive --format=tar HEAD | tar -x -C .site-dist
(cd .site-dist && rm -rf api scripts agent .github .claude BobW_CNT2.docx vercel.json site.wrangler.jsonc .gitignore .vercelignore)
dirty=$(git status --porcelain --untracked-files=no | grep -vE '^.. (api|scripts|agent)/' || true)
[[ -n $dirty ]] && print -r -- "Deploying HEAD $(git rev-parse --short HEAD); not shipped, uncommitted:
$dirty"
cp scripts/site-headers .site-dist/_headers
# Video sizes for the Range handling in scripts/site-worker.js
python3 -c '
import json, os
sizes = {}
for root, _, files in os.walk(".site-dist"):
    for f in files:
        if f.lower().endswith((".mp4", ".webm", ".mov", ".m4v")):
            p = os.path.join(root, f)
            sizes["/" + os.path.relpath(p, ".site-dist")] = os.path.getsize(p)
json.dump(sizes, open(".site-sizes.json", "w"))
print(len(sizes), "videos")'
api/node_modules/.bin/wrangler deploy -c site.wrangler.jsonc "$@"
