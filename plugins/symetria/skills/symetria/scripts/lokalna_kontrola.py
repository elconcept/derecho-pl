"""Adapter transportowy dla ChatGPT.com: oryginalna heurystyka i przykłady, bez MCP/Vertex."""
from __future__ import annotations

import argparse
from dataclasses import asdict
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "references" / "upstream" / "src"))

from symetria_mcp.core import sprawdz
from symetria_mcp.przyklady import pary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operacja", choices=("sprawdz", "przyklady"))
    args = parser.parse_args()
    dane = json.load(sys.stdin)
    if args.operacja == "sprawdz":
        pytanie, odpowiedz = dane["pytanie"], dane["odpowiedz"]
        if not pytanie.strip() or not odpowiedz.strip():
            raise ValueError("Pytanie i projekt odpowiedzi muszą zawierać tekst.")
        wynik = {"heurystyka": [asdict(t) for t in sprawdz(odpowiedz, pytanie)]}
    else:
        wynik = pary(dane.get("kod", ""))
    print(json.dumps(wynik, ensure_ascii=False))


if __name__ == "__main__":
    main()
