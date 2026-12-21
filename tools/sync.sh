#!/usr/bin/env bash
# 一鍵同步: 舊空間匯出 HTML -> 重新產生站台 -> push 到 GitHub (觸發 Pages 部署)
set -euo pipefail
cd "$(dirname "$0")/.."
python3 tools/build_site.py "$@"
PATHS="$(mktemp)"
find . -type f ! -name '*.muse-github-snapshot-sync.json*' -printf '%P\0' > "$PATHS"
MSG="Sync Stardust Hero RPG $(grep -o 'BUILD_VERSION="v[0-9]*"' index.html | head -1 | cut -d'"' -f2)"
/opt/hatch/bin/github push-files --owner s75831200136-code --repo stardust-hero-rpg \
  --branch main --message "$MSG" --source-dir "$PWD" --paths-file "$PATHS"
rm -f "$PATHS"
echo "Pushed. GitHub Actions will deploy Pages automatically."
