# Pytania do autora: MCP symetrii

Brak otwartych pytań.

## Do zrobienia przez autora

Wpis `concept` (projekt lunar-bonus-498205-d1) w `.env` nie ma `REFRESH_TOKEN`. Żadne z kont zalogowanych w gcloud na Macu nie ma uprawnień do tego projektu (06.12.2026: HTTP 403, `aiplatform.endpoints.predict`). Token wpisze to polecenie po zalogowaniu kontem, które jest właścicielem projektu:

```sh
uv run --directory /Users/tom/projects/legal/MCP/symetria symetria-zaloguj concept
```
