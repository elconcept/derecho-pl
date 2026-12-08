"""Lokalny pomiar bez wywołań Vertex. JSON na stdout może zawierać cytaty z akt."""
import argparse
from collections import Counter
import json
from pathlib import Path

from symetria_mcp.core import sprawdz, zdania


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[3])
    args = parser.parse_args()
    base = args.repo / "teczki-sprawy"
    files = sorted({*base.glob("*/analizy/*.md"), *base.glob("*/AGENTS.md")})
    if not files:
        parser.error("Nie znaleziono plików pod teczki-sprawy.")
    grupy = {}
    trafienia = []
    for path in files:
        group = "AGENTS.md" if path.name == "AGENTS.md" and path.parent.name != "analizy" else "analizy"
        counts = grupy.setdefault(group, Counter(pliki=0, zdania=0, trafienia=0, oznaczone_zdania=0))
        body = path.read_text(encoding="utf-8-sig")
        podzial = zdania(body)
        hits = sprawdz(body, podzial=podzial)
        counts.update(pliki=1, zdania=len(podzial), trafienia=len(hits),
                      oznaczone_zdania=len({hit.poczatek for hit in hits}))
        for hit in hits:
            trafienia.append({
                "plik": str(path.relative_to(args.repo)),
                "wiersz": body.count("\n", 0, hit.poczatek) + 1,
                "zdanie": hit.zdanie,
                "kod": hit.kod,
                "regula": hit.regula,
            })
    print(json.dumps({"grupy": grupy, "trafienia": trafienia}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
