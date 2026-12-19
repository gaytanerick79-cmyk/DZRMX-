# -*- coding: utf-8 -*-
"""
dazr_server.py — adaptador Flask/Chaquopy del orquestador DZR.
Expone dazr_unified.py como API HTTP local. Reemplaza los comandos node-*
(que no aplican en Android) y excluye train (requiere CUDA).
"""
from __future__ import annotations
import json, socket, threading, time
from pathlib import Path
from typing import Any, Optional

from flask import Flask, request, jsonify, send_from_directory, abort

import dazr_unified as orch  # orquestador íntegro

# ---------- estado ----------
_APP: Optional[Flask] = None
_CTX: Optional[Any] = None     # werkzeug.serving.make_server
_THREAD: Optional[threading.Thread] = None
_DATA_DIR: Optional[Path] = None
_PANEL_DIR: Optional[Path] = None


def _panel_dir() -> Path:
    """Los assets del panel se empaquetan en la app; en runtime llegan por filesDir/panel."""
    global _PANEL_DIR
    if _PANEL_DIR is None:
        # Chaquopy copia assets/ del APK a filesDir de la app; se resuelve aquí
        _PANEL_DIR = _DATA_DIR.parent / "panel"
    return _PANEL_DIR


def _free_port() -> int:
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def _build_app() -> Flask:
    app = Flask(__name__, static_folder=None)

    # ---------- panel estático ----------
    @app.get("/")
    def index():
        return send_from_directory(_panel_dir(), "index.html")

    @app.get("/<path:filename>")
    def static_files(filename: str):
        # permite .js, .css, .woff2, .png, etc.
        target = _panel_dir() / filename
        if not target.exists() or not target.is_file():
            abort(404)
        return send_from_directory(_panel_dir(), filename)

    # ---------- health ----------
    @app.get("/api/health")
    def health():
        return jsonify(ok=True, version="2.0.0", data_dir=str(_DATA_DIR))

    # ---------- CLI bridge ----------
    @app.post("/api/cli")
    def api_cli():
        payload = request.get_json(force=True, silent=True) or {}
        cmd = payload.get("command")
        args = payload.get("args") or []
        flags = payload.get("flags") or {}

        # bloqueos de compatibilidad
        if cmd == "train":
            return jsonify(ok=False, error="train_requires_desktop_cuda"), 501
        if cmd.startswith("node-") or cmd in {"node-setup", "node-dev", "node-server", "node-test"}:
            return jsonify(ok=False, error="node_commands_not_available_on_android"), 410

        try:
            out = orch.dispatch_command(cmd, args, flags, data_dir=str(_DATA_DIR))
            return jsonify(ok=True, output=out)
        except Exception as e:
            return jsonify(ok=False, error=f"{type(e).__name__}: {e}"), 500

    # ---------- registry ----------
    def _reg_path() -> Path:
        return _DATA_DIR / "data" / "registry.json"

    @app.get("/api/registry")
    def get_registry():
        p = _reg_path()
        if not p.exists():
            return jsonify(obras=[], releases=[])
        return app.response_class(p.read_text(encoding="utf-8"), mimetype="application/json")

    @app.put("/api/registry")
    def put_registry():
        payload = request.get_json(force=True)
        p = _reg_path()
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        return jsonify(ok=True)

    # ---------- bridges ----------
    @app.post("/api/bridge/csv")
    def bridge_csv():
        try:
            res = orch.bridge_csv_to_registry(str(_DATA_DIR))
            return jsonify(ok=True, result=res)
        except Exception as e:
            return jsonify(ok=False, error=str(e)), 500

    @app.post("/api/sprite")
    def api_sprite():
        palette = (request.get_json(silent=True) or {}).get("palette", "dzrl")
        try:
            res = orch.generate_sprite(str(_DATA_DIR), palette)
            return jsonify(ok=True, result=res)
        except Exception as e:
            return jsonify(ok=False, error=str(e)), 500

    @app.post("/api/oracle")
    def api_oracle():
        try:
            res = orch.generate_oracle_corpus(str(_DATA_DIR))
            return jsonify(ok=True, result=res)
        except Exception as e:
            return jsonify(ok=False, error=str(e)), 500

    return app


def start_server(files_dir: str) -> int:
    """Llamado desde MainActivity. Devuelve el puerto asignado."""
    global _APP, _CTX, _THREAD, _DATA_DIR, _PANEL_DIR
    if _CTX is not None:
        return _CTX.server_address[1]

    # filesDir contiene los assets de Chaquopy (panel/, vendor/, python/)
    _DATA_DIR = Path(files_dir) / "dzr_data"
    _DATA_DIR.mkdir(parents=True, exist_ok=True)
    _PANEL_DIR = Path(files_dir) / "panel"

    _APP = _build_app()
    port = _free_port()

    from werkzeug.serving import make_server
    _CTX = make_server("127.0.0.1", port, _APP, threaded=True)
    _THREAD = threading.Thread(target=_CTX.serve_forever, daemon=True)
    _THREAD.start()

    # espera activa hasta que el server responda
    for _ in range(50):
        try:
            s = socket.create_connection(("127.0.0.1", port), timeout=0.2)
            s.close(); break
        except OSError:
            time.sleep(0.1)
    return port


def stop_server() -> None:
    global _CTX
    if _CTX is not None:
        try: _CTX.shutdown()
        except Exception: pass
        _CTX = None