"""Prawdziwy Vertex, bez automatycznych prób po błędnej ocenie."""
import json
import os
from pathlib import Path

import pytest

from symetria_mcp.przyklady import przypadki
from symetria_mcp.dostepy import Dostepy
from symetria_mcp.sedzia import PROMPT_WERSJA, BladSedziego, BladVertex, Vertex

pytestmark = pytest.mark.vertex
VERTEX = Vertex()


def pomiar(id_przypadku, wynik):
    katalog = os.getenv("SYMETRIA_WYNIKI_VERTEX")
    if katalog:
        path = Path(katalog)
        path.mkdir(parents=True, exist_ok=True)
        (path / f"{id_przypadku}.json").write_text(
            json.dumps({"wersja": PROMPT_WERSJA, **wynik}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )


@pytest.mark.parametrize("case", przypadki(), ids=lambda case: case.identyfikator)
def test_leave_one_out(case):
    try:
        ocena, profil = VERTEX.ocen(case.pytanie, case.odpowiedz, pomin=case.identyfikator)
    except BladSedziego as exc:
        pomiar(case.identyfikator, {"blad": str(exc)})
        pytest.fail(str(exc), pytrace=False)
    kody = sorted({t.kod for t in ocena.trafienia})
    expected_status = "NIEZALICZONE" if case.kody else "ZALICZONE"
    zgodny = ocena.status == expected_status and (not case.kody or bool(set(kody) & set(case.kody)))
    pomiar(case.identyfikator, {
        "profil": profil, "status": ocena.status, "kody": kody, "oczekiwane": case.kody,
        "zgodny": zgodny, "ocena": ocena.model_dump(),
    })
    assert zgodny, f"{ocena.status} {kody}, oczekiwano {expected_status} {case.kody}"


@pytest.mark.parametrize("profil", Dostepy().wszystkie, ids=lambda p: p.nazwa)
def test_kazdy_dostep_z_env(profil):
    """Każdy wpis z .env osobno. Wpis niekompletny lub bez uprawnień: xfail informacyjny."""
    if not profil.kompletny:
        pomiar(f"_dostep_{profil.nazwa}", {"blad": "wpis niekompletny"})
        pytest.xfail("wpis niekompletny")
    try:
        ocena, _ = VERTEX.ocen(
            "Co oznacza odwołanie od decyzji administracyjnej?",
            "Odwołanie jest środkiem zaskarżenia decyzji administracyjnej.",
            profil=profil,
        )
    except BladVertex as exc:
        pomiar(f"_dostep_{profil.nazwa}", {"blad": str(exc)})
        pytest.xfail(str(exc))
    pomiar(f"_dostep_{profil.nazwa}", {"status": ocena.status, "profil": profil.nazwa})
