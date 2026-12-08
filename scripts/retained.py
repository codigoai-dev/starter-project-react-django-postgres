"""For `npm run remove`: the files a retired feature must keep, being its models and migrations and what they import."""

import ast
import json
import sys
from pathlib import Path


def retained(feature: str) -> list[str]:
    backend = Path("features", feature, "backend")
    package = ["features", feature, "backend"]
    queue = [backend / "apps.py", *backend.glob("models.py"), *backend.glob("models/**/*.py"), *backend.glob("migrations/**/*.py")]
    kept: set[Path] = set()

    def module_file(parts: list[str]) -> Path | None:
        path = Path(*parts)
        return next((p for p in (path.with_name(path.name + ".py"), path / "__init__.py") if p.is_file()), None)

    def add(parts: list[str]) -> None:
        # The module and the packages above it, within this feature. backend/__init__.py only when asked for below.
        if parts[:2] != package[:2]:
            return
        for length in range(2, len(parts) + 1):
            if parts[:length] != package and (file := module_file(parts[:length])):
                queue.append(file)

    while queue:
        file = queue.pop()
        if file in kept:
            continue
        kept.add(file)
        for node in ast.walk(ast.parse(file.read_text(encoding="utf-8"), str(file))):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    add(alias.name.split("."))
                    if alias.name.split(".") == package:  # a migration naming something in backend/__init__.py
                        queue.append(backend / "__init__.py")
            elif isinstance(node, ast.ImportFrom):
                base = list(file.parts[: -node.level]) if node.level else []
                base += node.module.split(".") if node.module else []
                add(base)
                for alias in node.names:
                    if module_file([*base, alias.name]):
                        add([*base, alias.name])
                    elif base == package:  # a name defined in backend/__init__.py itself
                        queue.append(backend / "__init__.py")
    return sorted(file.as_posix() for file in kept)


print(json.dumps(retained(sys.argv[1])))
