#!/bin/zsh
# Copy the tracked site files into .site-dist and deploy them to Cloudflare
# (Worker bob-site, served at bob.gistory.work; bob.vehicledesign.studio redirects). Uncommitted files are
# not included: commit first.
set -eu
cd "${0:A:h}/.."
rm -rf .site-dist && mkdir .site-dist
git ls-files | grep -vE '^(api|scripts|agent|\.github|\.claude)/|^BobW_CNT2\.docx$|^vercel\.json$|^site\.wrangler\.jsonc$|^\.gitignore$|^\.vercelignore$' \
  | rsync -a --files-from=- . .site-dist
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
