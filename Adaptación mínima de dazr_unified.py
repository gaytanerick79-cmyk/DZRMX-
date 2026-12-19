# --- anexo al final de dazr_unified.py ---
from typing import Any as _Any

def dispatch_command(command: str, args: list[str], flags: dict, data_dir: str) -> _Any:
    """Punto de entrada programático. No abre subprocesos npm/vite en Android."""
    global DZR_ROOT_DEFAULT, PY_OUT_DEFAULT
    DZR_ROOT_DEFAULT = Path(data_dir) / "dzr_v2"
    PY_OUT_DEFAULT   = Path(data_dir) / "dazr_out"
    DZR_ROOT_DEFAULT.mkdir(parents=True, exist_ok=True)
    PY_OUT_DEFAULT.mkdir(parents=True, exist_ok=True)

    cmd = command.strip().lower()
    if cmd == "analytics":  return _run_py_script("analytics", args, flags)
    if cmd == "sprite":     return _run_py_script("sprite", args, flags)
    if cmd == "oracle":     return _run_py_script("oracle", args, flags)
    if cmd == "bridge":     return bridge_csv_to_registry(data_dir)
    if cmd == "status":     return _status_report()
    if cmd == "list":       return _list_obras(data_dir)
    raise NotImplementedError(f"comando no soportado en Android: {cmd}")


def bridge_csv_to_registry(data_dir: str) -> dict:
    """CSV → registry.json. Implementación de referencia; ajustar al esquema real."""
    import csv as _csv
    src = Path(data_dir) / "canal_consolidado.csv"
    dst = Path(data_dir) / "data" / "registry.json"
    dst.parent.mkdir(parents=True, exist_ok=True)
    if not src.exists():
        return {"ok": False, "error": f"no existe {src}"}
    obras = []
    with src.open(encoding="utf-8") as fh:
        for i, row in enumerate(_csv.DictReader(fh), start=1):
            obras.append({
                "id": f"DZR-OBR-{i:03d}",
                "title": row.get("title") or row.get("titulo") or "—",
                "artist": row.get("artist") or row.get("artista") or "DZR",
                "views": int(row.get("views") or 0),
                "releases": [],
                "versions": [],
                "pipeline": [{"k": k, "done": False} for k in
                             ("texto","sketchbook","frames","composicion","verificacion","forense")],
            })
    dst.write_text(json.dumps({"obras": obras, "releases": []},
                              ensure_ascii=False, indent=2), encoding="utf-8")
    return {"ok": True, "obras": len(obras), "path": str(dst)}


def generate_sprite(data_dir: str, palette: str = "dzrl") -> dict:
    return _run_py_script("sprite", ["--pal", palette], {}, cwd=str(data_dir))


def generate_oracle_corpus(data_dir: str) -> dict:
    return _run_py_script("analytics", [], {"out": str(Path(data_dir) / "dazr_out")})


def _run_py_script(key: str, args: list[str], flags: dict, cwd: str | None = None) -> dict:
    """En Android no hay intérprete de sistema; los scripts se importan/ejecutan en proceso."""
    mod_map = {
        "analytics": "dazr_oracle_pipeline",
        "sprite":    "dazr_sprite",
    }
    mod_name = mod_map.get(key)
    if not mod_name:
        raise NotImplementedError(f"script desconocido: {key}")
    mod = __import__(mod_name)
    # cada script debe exponer run(**kwargs) → dict ; si no, se lanza
    if hasattr(mod, "run"):
        return mod.run(args=args, flags=flags, cwd=cwd)
    raise RuntimeError(f"{mod_name} no expone run(); adaptar para Android")


def _status_report() -> dict:
    return {"ok": True, "root": str(DZR_ROOT_DEFAULT), "out": str(PY_OUT_DEFAULT)}


def _list_obras(data_dir: str) -> list:
    p = Path(data_dir) / "data" / "registry.json"
    if not p.exists():
        return []
    return json.loads(p.read_text(encoding="utf-8")).get("obras", [])