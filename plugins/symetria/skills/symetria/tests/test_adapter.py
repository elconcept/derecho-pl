"""Testy wyłącznie warstwy transportowej skilla; oryginalny silnik pozostaje niezmieniony."""
from dataclasses import asdict
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "references" / "upstream" / "src"))
from symetria_mcp.core import sprawdz
from symetria_mcp.przyklady import pary, przypadki


def wywolaj(operacja, dane):
    return json.loads(subprocess.check_output(
        [sys.executable, str(ROOT / "scripts" / "lokalna_kontrola.py"), operacja],
        input=json.dumps(dane, ensure_ascii=False), text=True, encoding="utf-8",
    ))


class TestAdapter(unittest.TestCase):
    def test_regresja_i_brak_falszywej_oceny_sedziego(self):
        for przypadek in przypadki():
            with self.subTest(przypadek=przypadek.identyfikator):
                wynik = wywolaj("sprawdz", {"pytanie": przypadek.pytanie, "odpowiedz": przypadek.odpowiedz, "material": "nieprzekazywany do Vertex"})
                oczekiwane = [asdict(t) for t in sprawdz(przypadek.odpowiedz, przypadek.pytanie)]
                self.assertEqual(wynik, {"heurystyka": oczekiwane})

    def test_przyklady(self):
        for kod in ("", *"ABCDEFGHIJK", " d "):
            with self.subTest(kod=kod):
                self.assertEqual(wywolaj("przyklady", {"kod": kod}), pary(kod))


if __name__ == "__main__":
    unittest.main()
