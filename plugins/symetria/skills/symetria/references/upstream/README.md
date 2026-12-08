# MCP symetrii odpowiedzi prawnych

`symetria_sprawdz` ocenia gotowy projekt polskiej odpowiedzi prawnej. Zwraca sygnały lokalnej heurystyki, ocenę Gemini 4 Hydrogen i blok do wklejenia pod odpowiedzią. `symetria_przyklady` udostępnia kontrastowe przykłady filtrowane kodem A–K.

## Uruchomienie lokalne

Wymaga tylko `uv`. Z katalogu `MCP/symetria`:

```sh
uvx --from . symetria-mcp                                   # stdio
uvx --from . symetria-mcp --transport streamable-http       # HTTP
```

Z dowolnego katalogu (ten sam kod, zawsze bieżąca wersja):

```sh
uv run --directory /Users/tom/projects/legal/MCP/symetria symetria-mcp --transport streamable-http
```

Endpoint lokalny to `http://127.0.0.1:8765/mcp`. Port bierze się z `SYMETRIA_PORT` w środowisku, a bez niej z `.env` serwera. Instrukcje projektu są w [INSTRUKCJA_CZATU.md](docs/INSTRUKCJA_CZATU.md).

## Dostęp do Vertex

Dostępy są w pliku `.env` w katalogu `MCP/symetria` (inny plik: `SYMETRIA_ENV`). Każdy dostęp to grupa `VERTEX_<n>_*`. Serwer próbuje wpisów w kolejności numerów i przy każdym błędzie przechodzi do następnego. Wpis bez kompletu danych pomija. Plik jest czytany ponownie po zmianie, bez restartu.

- `TYP=refresh`: konto Google, pola `PROJEKT`, `CLIENT_ID`, `CLIENT_SECRET`, `REFRESH_TOKEN`, opcjonalnie `LOKALIZACJA` (domyślnie `global`).
- `TYP=klucz`: klucz API Vertex w polu `KLUCZ`, opcjonalnie `PROJEKT`.
- `SYMETRIA_MODEL` ustawia model dla wszystkich wpisów, `VERTEX_<n>_MODEL` dla jednego.

Serwer szuka `.env` najpierw w katalogu `MCP/symetria`, potem w bieżącym katalogu. Brakujący `REFRESH_TOKEN` wpisuje `uv run --directory /Users/tom/projects/legal/MCP/symetria symetria-zaloguj <nazwa>` po zalogowaniu w przeglądarce.

Testy: `uv run pytest -m 'not vertex'` (bez sieci) i `uv run pytest -m vertex`.

[Architektura i adaptery](docs/ARCHITEKTURA.md) · [Pomiary](docs/WYNIKI.md)
