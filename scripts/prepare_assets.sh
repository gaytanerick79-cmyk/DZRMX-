#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PANEL_SRC="${PANEL_SRC:-$ROOT/../frontend}"   # carpeta con el panel HTML del artefacto 1
PY_SRC="${PY_SRC:-$ROOT/../backend}"           # carpeta con dazr_unified.py etc.
ASSETS="$ROOT/app/src/main/assets"
PYDIR="$ROOT/app/src/main/python"

mkdir -p "$ASSETS/panel" "$ASSETS/vendor" "$ASSETS/icons" "$PYDIR"

# 1) Ejecutar vendor.mjs y gen-icons.mjs UNA VEZ con red
echo "[assets] vendorizando fuentes y QR…"
( cd "$PY_SRC" && node scripts/vendor.mjs && node scripts/gen-icons.mjs )

# 2) Copiar salidas vendorizadas al APK
cp -r "$PY_SRC/public/vendor/." "$ASSETS/vendor/"
cp -r "$PY_SRC/public/icons/."  "$ASSETS/icons/"

# 3) Copiar panel y sustituir <script> por versión con bridge
echo "[assets] copiando panel…"
cp "$PANEL_SRC/index.html" "$ASSETS/panel/index.html"
cp "$PANEL_SRC/styles.css" "$ASSETS/panel/styles.css"
cp "$PANEL_SRC/app.js"     "$ASSETS/panel/app.js"
cp "$ROOT/bridge.js"       "$ASSETS/panel/bridge.js"

# Reemplazar CDN por vendor local en index.html (sed ligero)
sed -i.bak \
  -e 's|https://cdn.jsdelivr.net/npm/@fontsource/[^"]*||g' \
  -e 's|https://cdn.jsdelivr.net/npm/qrcode-generator@[^"]*|./vendor/qrcode.min.js|g' \
  "$ASSETS/panel/index.html"
# Insertar <link> al fonts.css local y bridge.js al final
sed -i.bak \
  -e 's|</head>|<link rel="stylesheet" href="./vendor/fonts.css"><script src="./bridge.js"></script></head>|' \
  "$ASSETS/panel/index.html"

# 4) Copiar Python
echo "[assets] copiando scripts Python…"
cp "$PY_SRC/dazr_unified.py"            "$PYDIR/"
cp "$PY_SRC/dazr_oracle_pipeline.py"    "$PYDIR/"
cp "$PY_SRC/dazr_sprite.py"             "$PYDIR/"
cp "$ROOT/dazr_server.py"               "$PYDIR/"
# train_lora_ga4.py NO se copia (excluido por CUDA)
echo "[assets] listo. Assets en $ASSETS · Python en $PYDIR"