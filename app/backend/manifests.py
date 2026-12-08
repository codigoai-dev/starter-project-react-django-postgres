"""Reads core/manifest.json and features/*/manifest.json."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def modules():
    """(folder, manifest) for core and every feature that is on and has everything it requires."""
    found = {p.parent.name: (p.parent, json.loads(p.read_text())) for p in sorted((ROOT / "features").glob("*/manifest.json"))}
    found["core"] = (ROOT / "core", json.loads((ROOT / "core/manifest.json").read_text()))
    on, grew = [], True
    while grew:
        grew = False
        for name, (_, manifest) in found.items():
            if name not in on and manifest.get("enabled", True) and all(n in on for n in manifest["requires"]):
                on.append(name)
                grew = True
    return [found[name] for name in sorted(on)]


def django_apps():
    """Every module with models (backend/apps.py), on or off, so its tables and migration history are kept."""
    folders = [ROOT / "core", *sorted((ROOT / "features").iterdir())]
    return [".".join([*f.relative_to(ROOT).parts, "backend"]) for f in folders if (f / "backend/apps.py").is_file()]
