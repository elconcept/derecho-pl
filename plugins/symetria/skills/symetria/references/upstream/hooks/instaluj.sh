#!/bin/sh
# Bez argumentów wypisuje konfigurację. Zapis wymaga podania docelowego pliku JSON.
set -eu
katalog=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
exec python3 - "$katalog" "$@" <<'PY'
import argparse
import json
import os
from pathlib import Path
import shlex
import sys
import tempfile

katalog = Path(sys.argv[1])
parser = argparse.ArgumentParser(description="Wygeneruj albo dołącz lokalny hook Stop.")
parser.add_argument("--zapisz", type=Path, help="Plik settings.json Claude Code albo hooks.json Codexa")
args = parser.parse_args(sys.argv[2:])
skrypt = katalog / "symetria_hook.py"
polecenie = f"python3 -I {shlex.quote(str(skrypt))}"
hook = {"hooks": [{"type": "command", "command": polecenie, "timeout": 5}]}
if args.zapisz is None:
    print(json.dumps({"hooks": {"Stop": [hook]}}, indent=2, ensure_ascii=False))
    sys.exit()

cel = args.zapisz.expanduser().resolve()
if not cel.parent.is_dir():
    parser.error("Katalog docelowy musi istnieć.")
try:
    dane = json.loads(cel.read_text(encoding="utf-8")) if cel.exists() else {}
    stop = dane.setdefault("hooks", {}).setdefault("Stop", [])
    if not isinstance(stop, list):
        raise ValueError
except (AttributeError, OSError, TypeError, ValueError):
    parser.error("Plik docelowy nie ma obsługiwanej struktury JSON.")

if hook not in stop:
    stop.append(hook)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=cel.parent, delete=False) as plik:
        roboczy = Path(plik.name)
    try:
        roboczy.write_text(json.dumps(dane, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        os.replace(roboczy, cel)
    finally:
        roboczy.unlink(missing_ok=True)
print(cel)
PY
