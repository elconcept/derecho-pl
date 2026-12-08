"""Dostępy do Vertex AI czytane z pliku .env w katalogu serwera.

Wpisy VERTEX_<n>_* tworzą listę. Numer wyznacza kolejność prób.
Plik jest czytany ponownie po każdej zmianie, bez restartu serwera.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import os
from pathlib import Path
import re

KATALOG_SERWERA = Path(__file__).resolve().parents[2]
MODEL_DOMYSLNY = "gemini-4-hydrogen"
_WPIS = re.compile(r"^VERTEX_(\d+)_([A-Z_]+)$")
_LINIA = re.compile(r"^\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*?)\s*$")


def plik_dostepow() -> Path:
    """SYMETRIA_ENV, potem .env w katalogu serwera (uv run), potem .env w bieżącym katalogu (uvx)."""
    if os.getenv("SYMETRIA_ENV"):
        return Path(os.environ["SYMETRIA_ENV"]).expanduser()
    zrodlo = KATALOG_SERWERA / ".env"
    return zrodlo if zrodlo.is_file() else Path.cwd() / ".env"


def wczytaj_env(path: Path) -> dict[str, str]:
    wynik: dict[str, str] = {}
    try:
        linie = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return wynik
    for linia in linie:
        if linia.lstrip().startswith("#"):
            continue
        m = _LINIA.match(linia)
        if m:
            wartosc = m.group(2)
            if len(wartosc) >= 2 and wartosc[0] == wartosc[-1] and wartosc[0] in "\"'":
                wartosc = wartosc[1:-1]
            wynik[m.group(1)] = wartosc
    return wynik


@dataclass(frozen=True)
class Profil:
    nazwa: str
    typ: str
    projekt: str = ""
    lokalizacja: str = "global"
    model: str = MODEL_DOMYSLNY
    client_id: str = field(default="", repr=False)
    client_secret: str = field(default="", repr=False)
    refresh_token: str = field(default="", repr=False)
    klucz: str = field(default="", repr=False)
    numer: int = 0

    @property
    def kompletny(self) -> bool:
        if self.typ == "refresh":
            return all((self.projekt, self.client_id, self.client_secret, self.refresh_token))
        if self.typ == "klucz":
            return bool(self.klucz)
        return False

    @property
    def endpoint(self) -> str:
        host = "aiplatform.googleapis.com" if self.lokalizacja == "global" else f"{self.lokalizacja}-aiplatform.googleapis.com"
        sciezka = f"publishers/google/models/{self.model}:generateContent"
        if self.typ == "klucz" and not self.projekt:
            return f"https://{host}/v1/{sciezka}"
        return f"https://{host}/v1/projects/{self.projekt}/locations/{self.lokalizacja}/{sciezka}"


def profile(env: dict[str, str]) -> list[Profil]:
    model = env.get("SYMETRIA_MODEL") or MODEL_DOMYSLNY
    pola: dict[int, dict[str, str]] = {}
    for klucz, wartosc in env.items():
        m = _WPIS.match(klucz)
        if m:
            pola.setdefault(int(m.group(1)), {})[m.group(2)] = wartosc
    wynik = []
    for numer in sorted(pola):
        p = pola[numer]
        wynik.append(Profil(
            nazwa=p.get("NAZWA") or f"vertex_{numer}",
            typ=(p.get("TYP") or "").lower(),
            projekt=p.get("PROJEKT", ""),
            lokalizacja=p.get("LOKALIZACJA") or "global",
            model=p.get("MODEL") or model,
            client_id=p.get("CLIENT_ID", ""),
            client_secret=p.get("CLIENT_SECRET", ""),
            refresh_token=p.get("REFRESH_TOKEN", ""),
            klucz=p.get("KLUCZ", ""),
            numer=numer,
        ))
    return wynik


class Dostepy:
    """Lista profili z pliku, przeładowywana po zmianie pliku."""

    def __init__(self, path: Path | None = None):
        self.path = path or plik_dostepow()
        self._znacznik: tuple[float, int] | None = None
        self._env: dict[str, str] = {}
        self._profile: list[Profil] = []

    def _odswiez(self) -> None:
        try:
            st = self.path.stat()
            znacznik = (st.st_mtime, st.st_size)
        except OSError:
            znacznik = (0.0, -1)
        if znacznik != self._znacznik:
            self._env = wczytaj_env(self.path)
            self._profile = profile(self._env)
            self._znacznik = znacznik

    @property
    def wszystkie(self) -> list[Profil]:
        self._odswiez()
        return list(self._profile)

    @property
    def aktywne(self) -> list[Profil]:
        return [p for p in self.wszystkie if p.kompletny]

    @property
    def model(self) -> str:
        self._odswiez()
        return self._env.get("SYMETRIA_MODEL") or MODEL_DOMYSLNY

    def zmienna(self, nazwa: str, domyslna: str = "") -> str:
        self._odswiez()
        return self._env.get(nazwa, domyslna)
