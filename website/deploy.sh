#!/usr/bin/env bash
# Build the site and upload it to Cloudflare Pages (project "deutsch" -> de.amitpant.com.np).
# Needs: uv, and `npx wrangler login` done once. Run from anywhere.
set -euo pipefail
cd "$(dirname "$0")"
uv run build.py
npx wrangler pages deploy dist --project-name deutsch --branch main --commit-dirty=true
