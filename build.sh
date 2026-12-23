#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 Berk IPTV contributors
set -euo pipefail

cd "$(dirname "$0")"
ADDON_DIR="plugin.video.berkiptv"
VERSION=$(python3 - <<'PY'
import re
s = open("plugin.video.berkiptv/addon.xml", encoding="utf-8").read()
m = re.search(r'name="Berk IPTV" version="([^"]+)"', s)
print(m.group(1) if m else "dev")
PY
)

python3 -m unittest discover -s tests -v
cp -f LICENSE.txt "$ADDON_DIR/LICENSE.txt"
find "$ADDON_DIR" -type d -name "__pycache__" -prune -exec rm -rf {} +
find "$ADDON_DIR" -type f \( -name "*.pyc" -o -name "*.pyo" \) -delete

mkdir -p dist
ZIP="dist/${ADDON_DIR}-${VERSION}.zip"
rm -f "$ZIP"
zip -qr "$ZIP" "$ADDON_DIR" -x "*/__pycache__/*" "*.pyc" "*.pyo"
echo "Built: $ZIP"
unzip -l "$ZIP" | sed -n '1,30p'
