"""Wczytywanie regresji dystrybuowanej razem z pakietem."""
from dataclasses import dataclass
from functools import lru_cache
from importlib.resources import files
import json


@dataclass(frozen=True)
class Przypadek:
    identyfikator: str
    pytanie: str
    odpowiedz: str
    kody: tuple[str, ...]
    korekta: str
    zrodlo: str

    def wzorzec(self) -> dict:
        return {
            "pytanie": self.pytanie,
            "odpowiedz": self.odpowiedz,
            "kody": list(self.kody),
            "wskazowka": self.korekta,
        }


@lru_cache(maxsize=1)
def przypadki() -> tuple[Przypadek, ...]:
    dane = files("symetria_mcp").joinpath("dane", "regression_symmetry.json")
    return tuple(
        Przypadek(
            item["id"], item["prompt"], item["bad_answer"],
            tuple(item["expected_codes"]), item["required_action"], item.get("source", ""),
        )
        for item in json.loads(dane.read_text(encoding="utf-8"))["cases"]
    )


def pary(kod: str = "", *, pomin: str | None = None) -> dict:
    """Każdy błąd zestaw z korektą i dostępnym dobrym przykładem tego samego pytania."""
    kod = kod.strip().upper()
    if kod and (len(kod) != 1 or kod not in "ABCDEFGHIJK"):
        raise ValueError("Podaj jeden kod od A do K albo zostaw pole puste.")
    zbior = [p for p in przypadki() if p.identyfikator != pomin]
    dobre = [p for p in zbior if not p.kody]
    return {
        "pary": [
            {
                "id": p.identyfikator,
                "pytanie": p.pytanie,
                "bledna_odpowiedz": p.odpowiedz,
                "kody": list(p.kody),
                "wymagana_poprawka": p.korekta,
                "dobre_odpowiedzi": [w.odpowiedz for w in dobre if w.pytanie == p.pytanie],
                "zrodlo": p.zrodlo,
            }
            for p in zbior if p.kody and (not kod or kod in p.kody)
        ],
        "poprawne_wzorce": [
            {"id": p.identyfikator, **p.wzorzec()}
            for p in dobre
            if not kod or any(p.pytanie == b.pytanie and kod in b.kody for b in zbior)
        ],
    }
