import json
from pathlib import Path

import pytest

from symetria_mcp.core import sprawdz, zdania
from symetria_mcp.przyklady import przypadki

CASES = przypadki()
KODY = {case.identyfikator: case.kody for case in CASES}
PYTANIA = {case.identyfikator: case.pytanie for case in CASES}
WARIANTY = json.loads(Path(__file__).with_name("warianty.json").read_text(encoding="utf-8"))


def test_regresja_analogiczna_do_repo():
    repo = Path(__file__).resolve().parents[3]
    oryginal = repo / ".examples/przyklady-regresji/regression_symmetry.json"
    if oryginal.is_file():
        kopia = Path(__file__).resolve().parents[1] / "src/symetria_mcp/dane/regression_symmetry.json"
        assert kopia.read_bytes() == oryginal.read_bytes()


@pytest.mark.parametrize("case", CASES, ids=lambda case: case.identyfikator)
def test_regresja(case):
    hits = sprawdz(case.odpowiedz, case.pytanie)
    if not case.kody:
        assert hits == []
    else:
        assert {t.kod for t in hits} & set(case.kody)
        assert all(case.odpowiedz[t.poczatek:].startswith(t.zdanie) for t in hits)


def test_pokrycie_wariantow():
    assert set(WARIANTY["parafrazy"]) == {case.identyfikator for case in CASES if case.kody}
    assert all(len(set(variants)) == 2 for variants in WARIANTY["parafrazy"].values())
    assert len(set(WARIANTY["neutralne"])) >= 10


@pytest.mark.parametrize(
    ("case_id", "wariant"),
    [pytest.param(case_id, variant, id=f"{case_id}-{i}") for case_id, variants in
     WARIANTY["parafrazy"].items() for i, variant in enumerate(variants, start=1)],
)
def test_parafraza(case_id, wariant):
    hits = sprawdz(wariant, PYTANIA[case_id])
    assert set(KODY[case_id]) & {t.kod for t in hits}


@pytest.mark.parametrize("wariant", WARIANTY["neutralne"], ids=range(len(WARIANTY["neutralne"])))
def test_neutralne(wariant):
    assert sprawdz(wariant) == []


def test_podzial_cytaty_i_skroty():
    body = '# Tytuł\n> Notatka stanowi fakt, bo pochodzi od Policji.\n\nArt. 244 § 3 k.p.k. dotyczy zatrzymania. Sąd przesłuchał świadka.\n'
    assert [s.tekst for s in zdania(body)] == [
        "Art. 244 § 3 k.p.k. dotyczy zatrzymania.", "Sąd przesłuchał świadka."
    ]
    assert sprawdz(body) == []
