"""Dwa narzędzia MCP, dostępne przez stdio i Streamable HTTP."""
import argparse
import asyncio
from dataclasses import asdict
import os
from typing import Any
from uuid import uuid4

from mcp.server.fastmcp import FastMCP

from . import core
from .przyklady import pary
from .dostepy import MODEL_DOMYSLNY, Dostepy
from .sedzia import PROMPT_WERSJA, BladSedziego, Vertex


def blok_wyniku(status: str, kody: set[str], liczba: int, przebieg: str, *, brak_sedziego: bool) -> str:
    lista = ", ".join(sorted(kody)) or "—"
    blad = " | ocena Vertex niedostępna" if brak_sedziego else ""
    return f"[SYMETRIA] {status} | trafienia {liczba} | kody {lista} | przebieg {przebieg}{blad}"


def utworz_serwer(*, port: int = 8765, sedzia: Vertex | None = None) -> FastMCP:
    vertex = sedzia if sedzia is not None else Vertex()
    mcp = FastMCP(
        "symetria",
        instructions=(
            "Przed wysłaniem kompletnej odpowiedzi prawnej wywołaj symetria_sprawdz. "
            "Po wykryciu uchybienia popraw projekt i sprawdź ponownie. "
            "Dołącz blok wynikowy ostatniej kontroli po sprawdzeniu wersji końcowej."
        ),
        host="127.0.0.1",
        port=port,
        stateless_http=True,
        json_response=True,
    )

    @mcp.tool()
    async def symetria_sprawdz(pytanie: str, odpowiedz: str, material: str = "") -> dict[str, Any]:
        """Sprawdza pełny projekt odpowiedzi prawnej. Przekazuje trzy pola do Vertex AI."""
        if not pytanie.strip() or not odpowiedz.strip():
            raise ValueError("Pytanie i projekt odpowiedzi muszą zawierać tekst.")
        przebieg = uuid4().hex[:16]
        heurystyka = core.sprawdz(odpowiedz, pytanie)
        dane_sedziego = None
        blad = None
        unikalne = {(t.kod, " ".join(t.zdanie.split())) for t in heurystyka}
        try:
            ocena, profil = await asyncio.to_thread(vertex.ocen, pytanie, odpowiedz, material)
            dane_sedziego = {"profil": profil, **ocena.model_dump()}
            unikalne.update((t.kod, " ".join(t.zdanie.split())) for t in ocena.trafienia)
            status = ocena.status
        except BladSedziego as exc:
            status = "NIEZALICZONE"
            blad = str(exc)
        kody = {kod for kod, _ in unikalne}
        return {
            "status": status,
            "przebieg": przebieg,
            "heurystyka": [asdict(t) for t in heurystyka],
            "sedzia": dane_sedziego,
            "model": getattr(vertex, "model", MODEL_DOMYSLNY),
            "wersja_promptu": PROMPT_WERSJA,
            "blad_oceny": blad,
            "liczba_trafien": len(unikalne),
            "kody": sorted(kody),
            "blok": blok_wyniku(status, kody, len(unikalne), przebieg, brak_sedziego=blad is not None),
        }

    @mcp.tool()
    def symetria_przyklady(kod: str = "") -> dict[str, Any]:
        """Zwraca kontrastowe przykłady z regresji, opcjonalnie filtrowane jednym kodem A–K."""
        return pary(kod)

    return mcp


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--transport", choices=("stdio", "streamable-http"), default="stdio")
    args = parser.parse_args()
    port = 8765
    if args.transport == "streamable-http":
        try:
            port = int(os.getenv("SYMETRIA_PORT") or Dostepy().zmienna("SYMETRIA_PORT", "8765"))
            if not 1 <= port <= 65535:
                raise ValueError
        except ValueError:
            parser.error("SYMETRIA_PORT musi być liczbą z zakresu 1–65535.")
    utworz_serwer(port=port).run(transport=args.transport)


if __name__ == "__main__":
    main()
