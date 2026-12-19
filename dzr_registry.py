#!/usr/bin/env python3
# Copyright © DAZRLABS 2026 — Licensed under the Apache License, Version 2.0
"""Registro de obras y versiones DZR (gobernanza: LABORATORIO -> CANAL OFICIAL) con procedencia.
Identificador persistente por obra (DZR-OBR-NNN) y versiones LAB-v01, LAB-v02, OFF-v01.
NO asigna identificadores ni da por documentada una autorización: todo se registra solo cuando el autor lo ordena y los derechos
quedan 'POR CONFIRMAR' hasta que se declare --auth-documented (autorización por escrito).
Uso: dzr_registry.py [--registry registry/obras.json] CMD ...
  init [--seed plantilla.json] | add-work --title T --artist A | add-version --work ID --stage lab|oficial [...] |
  attach-release --work ID --version LAB-v01 --release-dir DIR | list | show --work ID | describe --work ID --version LAB-v01"""
import argparse, json, os, sys
from collections import defaultdict
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
PREFIX = {"lab": "LAB", "oficial": "OFF"}
now = lambda: datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def load(p): return json.load(open(p)) if os.path.exists(p) else {"schema": "dzr-registry/1", "obras": []}
def save(p, d): os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True); json.dump(d, open(p, "w"), indent=1, ensure_ascii=False)

def next_id(d):
    n = max([int(o["id"].split("-")[-1]) for o in d["obras"] if str(o.get("id", "")).startswith("DZR-OBR-")] + [0]) + 1
    return f"DZR-OBR-{n:03d}"

def get(d, wid):
    for o in d["obras"]:
        if o.get("id") == wid: return o
    sys.exit(f"obra no encontrada: {wid}")

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--registry", default="registry/obras.json"); sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("init"); s.add_argument("--seed")
    s = sub.add_parser("add-work"); s.add_argument("--title", required=True); s.add_argument("--artist", required=True); s.add_argument("--notes", default="")
    s = sub.add_parser("add-version"); s.add_argument("--work", required=True); s.add_argument("--stage", required=True, choices=["lab", "oficial"]); s.add_argument("--channel", default="")
    s.add_argument("--instrumental-credit", default=""); s.add_argument("--beat-link", default=""); s.add_argument("--own-beat", action="store_true"); s.add_argument("--auth-documented", action="store_true")
    s.add_argument("--auth-ref", default="", help="referencia del documento de autorización (archivo/mensaje)"); s.add_argument("--lyrics-by", default=""); s.add_argument("--visual-by", default="")
    s.add_argument("--generative", default="", help="recursos generativos usados"); s.add_argument("--notes", default="")
    s = sub.add_parser("attach-release"); s.add_argument("--work", required=True); s.add_argument("--version", required=True); s.add_argument("--release-dir", required=True)
    sub.add_parser("list"); s = sub.add_parser("show"); s.add_argument("--work", required=True)
    s = sub.add_parser("describe"); s.add_argument("--work", required=True); s.add_argument("--version", required=True); s.add_argument("--links"); a = ap.parse_args(); d = load(a.registry)
    if a.cmd == "init":
        if os.path.exists(a.registry): sys.exit("el registro ya existe; no se sobrescribe")
        d = {"schema": "dzr-registry/1", "creado_utc": now(), "obras": []}
        if a.seed:
            for e in json.load(open(a.seed))["entradas"]: d["obras"].append({"id": None, "estado": "por_identificar", **e, "versiones": []})
        save(a.registry, d); print(f"registro creado: {a.registry} ({len(d['obras'])} entradas por identificar, sin identificadores asignados)")
    elif a.cmd == "add-work":
        o = {"id": next_id(d), "titulo": a.title, "artista": a.artist, "estado": "registrada", "notas": a.notes, "creada_utc": now(), "versiones": []}; d["obras"].append(o); save(a.registry, d); print("obra:", o["id"], a.title)
    elif a.cmd == "add-version":
        o = get(d, a.work); n = sum(v["stage"] == a.stage for v in o["versiones"]) + 1; label = f"{PREFIX[a.stage]}-v{n:02d}"
        v = {"label": label, "stage": a.stage, "canal": a.channel, "creada_utc": now(),
             "instrumental": {"credito": a.instrumental_credit, "enlace": a.beat_link, "propio": a.own_beat},
             "autorizacion": {"documentada_por_escrito": a.auth_documented, "referencia": a.auth_ref,
                              "alcance_requerido": ["sincronizacion con video", "publicacion en YouTube", "edicion y transformacion de la obra", "atribucion", "condiciones de retirada"]},
             "letra_e_interpretacion": a.lyrics_by, "produccion_visual": a.visual_by, "recursos_generativos": a.generative, "notas": a.notes,
             "reglas": ({"monetizacion": False, "content_id": False, "distribucion_plataformas_musicales": False} if a.stage == "lab" else {"monetizacion": "sujeta a derechos y licencias documentados"}),
             "master": None, "publicada_utc": None}
        if a.stage == "oficial" and not a.own_beat: print("AVISO: una versión OFICIAL debería usar instrumental propio (--own-beat).")
        if a.stage == "lab" and not a.auth_documented: print("AVISO: autorización del instrumental POR CONFIRMAR: documéntala por escrito antes de publicar.")
        o["versiones"].append(v); save(a.registry, d); print("versión:", a.work, label)
    elif a.cmd == "attach-release":
        o = get(d, a.work); v = next((x for x in o["versiones"] if x["label"] == a.version), None) or sys.exit("versión no encontrada")
        h = json.load(open(os.path.join(a.release_dir, "HASHES.json"))); r = json.load(open(os.path.join(a.release_dir, "release.json"))); ch = h["content_hashes"]; first = next(iter(ch))
        v["master"] = {"release_dir": os.path.basename(a.release_dir.rstrip("/")), "titulo_tag": r["meta"].get("title"), "genero_tag": r["meta"].get("genre"), "ean_provisional": r["meta"].get("ean_provisional"),
                       "contenido_audio_sha256": ch[first]["sha256"], "contenido_audio_sha512": ch[first]["sha512"], "hashes_utc": h["timestamp_utc"], "nota": "hash de contenido (PCM); los hashes de bytes pueden cambiar si el servicio de archivos añade C2PA"}
        save(a.registry, d); print("master vinculado a", a.work, a.version)
    elif a.cmd == "list":
        for o in d["obras"]: print(f"{o.get('id') or 'POR_ASIGNAR':12s} {o.get('titulo', '?'):28s} {o.get('estado', ''):16s} " + ", ".join(v["label"] for v in o["versiones"]))
    elif a.cmd == "show": print(json.dumps(get(d, a.work), indent=1, ensure_ascii=False))
    elif a.cmd == "describe":
        o = get(d, a.work); v = next((x for x in o["versiones"] if x["label"] == a.version), None) or sys.exit("versión no encontrada"); links = json.load(open(a.links)) if a.links else {}
        tpl = open(os.path.join(HERE, "..", "templates", "descripcion_lab.md" if v["stage"] == "lab" else "descripcion_oficial.md"), encoding="utf-8").read()
        auth = "Uso no lucrativo autorizado por el productor." if v["autorizacion"]["documentada_por_escrito"] else "AUTORIZACIÓN DEL PRODUCTOR: POR CONFIRMAR (documentar por escrito: sincronización con video, publicación en YouTube, edición/transformación, atribución y condiciones de retirada)."
        m = defaultdict(lambda: "[POR COMPLETAR]", {"obra_titulo": o["titulo"].upper(), "version_label": v["label"], "instrumental_credit": v["instrumental"]["credito"] or "[POR COMPLETAR]", "beat_link": v["instrumental"]["enlace"] or "[LINK BEAT ORIGINAL]",
             "autorizacion_texto": auth, "letra_interpretacion": v["letra_e_interpretacion"] or o["artista"], "produccion_visual": v["produccion_visual"] or "[POR COMPLETAR]", "work_id": o["id"], **links})
        print(tpl.format_map(m))

if __name__ == "__main__": main()