#!/usr/bin/env bash
# Copyright © DAZRLABS 2026 — Licensed under the Apache License, Version 2.0
# Prueba de humo del toolkit con material SINTÉTICO. Uso: bash tests/smoke_test.sh   (requiere python3 + numpy/scipy/PIL/opencv/sklearn/reportlab + ffmpeg)
set -e; HERE="$(cd "$(dirname "$0")/.." && pwd)"; T="$(mktemp -d)"; S="$HERE/skills/dzr-cyberpsy-pipeline/scripts"; export PYTHONUTF8=1
python3 "$HERE/tests/make_synthetic.py" "$T"
echo "[1] la puerta de metarreflexión debe DETENER si falta artista/género/etapa"
if python3 "$S/dzr_release.py" "$T/sintetico.wav" "$T/r0" --title Prueba 2>&1 | grep -q "PRE-VUELO: falta"; then echo "    OK (se detuvo)"; else echo "    FALLO"; exit 1; fi
echo "[2] sin --confirmado no procesa"
python3 "$S/dzr_release.py" "$T/sintetico.wav" "$T/r0" --title Prueba --artist DZR --profile rap --stage lab 2>&1 | grep -q "Detenido" && echo "    OK"
echo "[3] release rap, etapa laboratorio"
python3 "$S/dzr_release.py" "$T/sintetico.wav" "$T/r1" --title "Prueba Rap" --artist DZR --profile rap --stage lab --collective DARKMOONWAVES --label "LUNARAVER§•REC" --work-id DZR-OBR-001 --version-label LAB-v01 --instrumental "Productor de prueba" --cover "$T/portada.jpg" --confirmado | tail -1
echo "[4] release psytrance (EQ derivado)"
python3 "$S/dzr_release.py" "$T/sintetico.wav" "$T/r2" --title "Prueba Psy" --artist "Artista de prueba" --profile psytrance --stage na --cover "$T/portada.jpg" --confirmado | tail -1
python3 - "$T" <<'PY'
import json, sys, subprocess, glob, os
T = sys.argv[1]
for d, perfil in (("r1", "rap"), ("r2", "psytrance")):
    r = json.load(open(f"{T}/{d}/release.json")); ean = r["meta"]["ean_provisional"]; v = r["resultado"]["verificacion"]; m = r["resultado"]["masters"]
    assert ean.startswith("750") and len(ean) == 13 and v["ean_decodifica"] and v["qr_decodifica"], (d, ean, v)
    assert (perfil == "rap") == (list(m) == ["fiel"]), (d, list(m))      # rap: solo master transparente; psytrance: fiel + derivado
    for f in glob.glob(f"{T}/{d}/*_master_48k24.flac") + glob.glob(f"{T}/{d}/*_320kbps.mp3") + [f"{T}/{d}/HASHES.txt", f"{T}/{d}/DAZRLABS_distribution_card.pdf", f"{T}/{d}/qr_DAZRLABS.png"]: assert os.path.getsize(f) > 1000, f
    tags = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format_tags", "-of", "default=nw=1", glob.glob(f"{T}/{d}/*_master_48k24.flac")[0]], capture_output=True, text=True).stdout
    assert "copyright=© DAZRLABS 2026" in tags and "license=Apache-2.0" in tags, tags
    print(f"    {d}: perfil {perfil} OK | EAN {ean} | masters {list(m)} | {m[list(m)[0]]['lufs']:.1f} LUFS TP {m[list(m)[0]]['tp']:.1f}")
r = json.load(open(f"{T}/r1/release.json"))["meta"]; assert r["stage"] == "lab" and r["work_id"] == "DZR-OBR-001" and "POR CONFIRMAR" in r["rights_note"], r
print("    etiquetas de gobernanza (etapa, id de obra, derechos POR CONFIRMAR): OK")
PY
echo "[5] registro + vínculo con el release"
cd "$T" && python3 "$S/dzr_registry.py" init && python3 "$S/dzr_registry.py" add-work --title "Prueba Rap" --artist DZR && python3 "$S/dzr_registry.py" add-version --work DZR-OBR-001 --stage lab >/dev/null && python3 "$S/dzr_registry.py" attach-release --work DZR-OBR-001 --version LAB-v01 --release-dir "$T/r1"
echo "[6] pipeline de video (sin red, sin qiskit)"
V="$HERE/skills/dzr-video-generation/scripts"; printf 'La señal cruza el umbral.\n\nUna red de luz despierta.\n\nAl final solo queda el pulso.\n' > "$T/g.txt"
python3 "$V/sketchbook.py" --input "$T/g.txt" --output "$T/v/sketchbook.json" --size 270x480 --fps 10 --palette "#0a0a14,#7b3fe4,#18d6c8,#d4a437,#e8e8f4" >/dev/null && python3 "$V/compose.py" "$T/v" --trans-frames 4 | tail -1
python3 "$V/verify_style.py" --frames "$T/v/frames" --palette "#0a0a14,#7b3fe4,#18d6c8,#d4a437,#e8e8f4" | head -1
python3 "$V/forensic_analysis.py" --frames "$T/v/frames" --out "$T/v/analysis" --video "$T/v/out/video.mp4" | tail -1
echo "TODAS LAS PRUEBAS PASARON"
