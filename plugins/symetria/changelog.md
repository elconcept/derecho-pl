# Changelog — symetria

## 0.1.0 — 2026-12-08

Źródło: `elconcept/legal/MCP/symetria`, commit `f51f23136ac11483fa6a9718542d94899183e240` (rzeczywista pisownia ścieżki w Git). Cel: `elconcept/derecho-pl/plugins/symetria`. Zakres: wyłącznie adaptacja dystrybucji i wywołania do ChatGPT.com; bez zmian kryteriów merytorycznych, reguł, heurystyki, przykładów, promptu sędziego, kontraktu, statusów lub procedury źródłowej.

### 1. Import plików źródłowych

**BYŁO:** pliki w projekcie MCP. **MA BYĆ:** 25 plików w `skills/symetria/references/upstream/` w niezmienionym układzie i treści. **UZASADNIENIE:** zachowanie kompletnego źródła i reprodukowalności, bez instalowania serwera MCP, zależności, hooków ani konfiguracji lokalnej w ChatGPT.com. Pliki wdrożeniowe, historyczne pomiary i ich ścieżki są wyłącznie archiwum, nie poleceniami wykonawczymi dla skilla. Poniżej wykaz każdego skopiowanego pliku i jego źródłowy Git blob SHA.

| BYŁO — ścieżka w MCP/symetria | MA BYĆ — ścieżka względna pluginu | SHA źródłowe | Zmiana treści |
|---|---|---|---|
| `.gitignore` | `skills/symetria/references/upstream/.gitignore` | `17cd2fc3b7f05ee0beec0759af336a4636b73c03` | 1:1 |
| `README.md` | `skills/symetria/references/upstream/README.md` | `8597cf962fe784a4a1ce415b651141d67b8e605b` | 1:1 |
| `docs/ARCHITEKTURA.md` | `skills/symetria/references/upstream/docs/ARCHITEKTURA.md` | `15d4a8d00dea7f074528e9a2b5151a3c1b5c91ff` | 1:1 |
| `docs/INSTRUKCJA_CZATU.md` | `skills/symetria/references/upstream/docs/INSTRUKCJA_CZATU.md` | `43961293d5d3fa1430f476093cd37de68836fac1` | 1:1 |
| `docs/PYTANIA.md` | `skills/symetria/references/upstream/docs/PYTANIA.md` | `14887c983535f365519261c7ca52131b21297fdf` | 1:1 |
| `docs/WYNIKI.md` | `skills/symetria/references/upstream/docs/WYNIKI.md` | `b067d01550080092e899ed8487b7d8e06590b7b8` | 1:1 |
| `hooks/instaluj.sh` | `skills/symetria/references/upstream/hooks/instaluj.sh` | `c6b29690543ddaef363ececfd7f581a198c52f87` | 1:1 |
| `hooks/symetria_hook.py` | `skills/symetria/references/upstream/hooks/symetria_hook.py` | `fbf068bc0c71e656549afb7de72e1d1c0d08d4ae` | 1:1 |
| `pyproject.toml` | `skills/symetria/references/upstream/pyproject.toml` | `e4dc6e6605ed3781eca52ecc25522c232075f4d9` | 1:1 |
| `scripts/pomiar_korpusu.py` | `skills/symetria/references/upstream/scripts/pomiar_korpusu.py` | `c1c1df9327746eb912673338648bb14d5e050949` | 1:1 |
| `src/symetria_mcp/__init__.py` | `skills/symetria/references/upstream/src/symetria_mcp/__init__.py` | `08bf5dd13c10430acf78b22d270a61abca99424c` | 1:1 |
| `src/symetria_mcp/core.py` | `skills/symetria/references/upstream/src/symetria_mcp/core.py` | `606cbe4d17e4e9c70fdaf14257a5d68bc361ef83` | 1:1 |
| `src/symetria_mcp/dane/regression_symmetry.json` | `skills/symetria/references/upstream/src/symetria_mcp/dane/regression_symmetry.json` | `61280cb488528d2d51dda5a5afdc132a73de145d` | 1:1 |
| `src/symetria_mcp/dostepy.py` | `skills/symetria/references/upstream/src/symetria_mcp/dostepy.py` | `f5535a11afff50473d96cd8b5a0f7b5a5882772b` | 1:1 |
| `src/symetria_mcp/przyklady.py` | `skills/symetria/references/upstream/src/symetria_mcp/przyklady.py` | `25f96d8b7c90933149ad08866f7d1fd647c7571b` | 1:1 |
| `src/symetria_mcp/sedzia.py` | `skills/symetria/references/upstream/src/symetria_mcp/sedzia.py` | `3bc472da82af1c09e6bdfc34673bfcb15fc144a9` | 1:1 |
| `src/symetria_mcp/server.py` | `skills/symetria/references/upstream/src/symetria_mcp/server.py` | `fc1a9ba1dbbc005ad1cbefbb906434fc08a10176` | 1:1 |
| `src/symetria_mcp/zaloguj.py` | `skills/symetria/references/upstream/src/symetria_mcp/zaloguj.py` | `ce886143f5d63fb045ed5f46cb8c9b168078f1e4` | 1:1 |
| `tests/test_core.py` | `skills/symetria/references/upstream/tests/test_core.py` | `d0880c323849fd29563a654d794b5d3813271cea` | 1:1 |
| `tests/test_hook.py` | `skills/symetria/references/upstream/tests/test_hook.py` | `b6a4bf694da3c622a7fd124beb7c3abbbb34e874` | 1:1 |
| `tests/test_sedzia.py` | `skills/symetria/references/upstream/tests/test_sedzia.py` | `a50bc64ea31763560455e75df1dc3bbe754dd1f5` | 1:1 |
| `tests/test_serwer.py` | `skills/symetria/references/upstream/tests/test_serwer.py` | `cd9e8b8d2c12298005e4d2be16972803de506037` | 1:1 |
| `tests/test_vertex.py` | `skills/symetria/references/upstream/tests/test_vertex.py` | `99dbf24c248e6628f1f93e70a46ee028a41faa43` | 1:1 |
| `tests/warianty.json` | `skills/symetria/references/upstream/tests/warianty.json` | `322581c3b7f642991974ff59e523408af4eb5da7` | 1:1 |
| `uv.lock` | `skills/symetria/references/upstream/uv.lock` | `b4c80b9cb4e7b33062d444ce5cdd9542379535f0` | 1:1 |

### 2. Wyłączenie pliku środowiskowego

**BYŁO:** `.env` w katalogu MCP. **MA BYĆ:** nie jest kopiowany ani odczytywany. **UZASADNIENIE:** poświadczenia i prywatna konfiguracja Vertex należą do osobno podłączonego serwera; publiczny marketplace nie może ich dystrybuować. Żaden plik źródłowy nie został zmieniony w repo legal.

### 3. Entrypoint skilla

**BYŁO:** `docs/INSTRUKCJA_CZATU.md`. **MA BYĆ:** `skills/symetria/SKILL.md` z frontmatter `name: symetria`, `description: "Kontrola symetrii polskich odpowiedzi prawnych przed wysłaniem: uchybienia A–K, testy O/P/S, heurystyka i niezależna ocena sędziego."`, sekcją adaptera technicznego i całą instrukcją źródłową przytoczoną dosłownie. **UZASADNIENIE:** wymóg odkrywania skilla w ChatGPT.com i jawne rozróżnienie osobnego konektora od lokalnego wykonania.

Dodana sekcja (pełne brzmienie):

## Adapter techniczny ChatGPT.com

- Wywołuj rzeczywiście dostępne narzędzia `symetria_sprawdz` i `symetria_przyklady` osobno podłączonego MCP; prefiks konektora może się różnić, lecz kontrakt narzędzi musi odpowiadać oryginałowi. Plugin nie rejestruje ani nie uruchamia serwera MCP.
- Jeżeli `symetria_sprawdz` jest niedostępne, a środowisko pozwala wykonać Python 3.11+, uruchom [lokalny adapter](scripts/lokalna_kontrola.py) poleceniem `python3 scripts/lokalna_kontrola.py sprawdz` z obiektem JSON `pytanie`, `odpowiedz`, opcjonalnie `material` na standardowym wejściu. Adapter wywołuje oryginalne `core.sprawdz` bez Vertex; zwraca jedynie pole `heurystyka`. Włącz te trafienia do własnej kontroli kontekstu. Nie traktuj ich jako oceny sędziego ani nie generuj na ich podstawie statusu, identyfikatora przebiegu lub bloku MCP. Gdy pełna kontrola jest niedostępna, stosuj poniższą procedurę niedostępności MCP, także jeśli nie można wykonać skryptu.
- Jeżeli `symetria_przyklady` jest niedostępne, uruchom `python3 scripts/lokalna_kontrola.py przyklady` z JSON `{"kod":"D"}` (lub pustym kodem) na standardowym wejściu. Adapter zwraca wynik oryginalnego `przyklady.pary`. Gdy wykonanie skryptu jest niemożliwe, odczytaj [regresję](references/upstream/src/symetria_mcp/dane/regression_symmetry.json) i zastosuj filtrowanie opisane w [oryginalnym kodzie przykładów](references/upstream/src/symetria_mcp/przyklady.py).
- [RULES.md](RULES.md) to wierna kopia instrukcji źródłowej. Cała instrukcja wykonawcza została także przytoczona poniżej bez zmian. [Kontrakt i prompt niezależnego sędziego](references/upstream/src/symetria_mcp/sedzia.py) oraz pozostałe pliki w `references/upstream/` stanowią zachowane źródło; nie uruchamiaj z nich serwera MCP, hooków, logowania do Vertex ani instalacji zależności. Nie zastępuj niezależnego sędziego samooceną modelu.

### 4. Zachowanie instrukcji jako RULES.md

**BYŁO:** brak pliku `RULES.md`. **MA BYĆ:** `skills/symetria/RULES.md`, kopia 1:1 `docs/INSTRUKCJA_CZATU.md`. **UZASADNIENIE:** konwencja skilli marketplace; bez dodawania reguł.

### 5. Lokalny adapter wykonania

**BYŁO:** heurystyka i przykłady dostępne przez MCP lub kod lokalny. **MA BYĆ:** nowy `skills/symetria/scripts/lokalna_kontrola.py` (Python standard library; JSON stdin/stdout). `sprawdz` wywołuje niezmienione `core.sprawdz(odpowiedz, pytanie)` i zwraca wyłącznie `heurystyka`; `przyklady` wywołuje niezmienione `przyklady.pary(kod)` i zwraca jego kontrakt. **UZASADNIENIE:** ChatGPT.com nie uruchamia lokalnych hooków ani serwera MCP. Lokalny adapter nie uruchamia Vertex, nie tworzy statusu, identyfikatora ani bloku sędziego; brak sędziego pozostaje niedostępnością pełnej kontroli zgodnie z instrukcją źródłową.

### 6. Test adaptera

**BYŁO:** testy źródłowego serwera, heurystyki i regresji. **MA BYĆ:** dodatkowy `skills/symetria/tests/test_adapter.py` sprawdzający zgodność JSON z bezpośrednimi wywołaniami oryginału dla wszystkich przypadków regresji i filtrów kodów; brak fałszywej oceny sędziego. **UZASADNIENIE:** sprawdzenie nowej granicy transportowej bez ingerencji w testy źródłowe.

### 7. Metadane i rejestracja

| BYŁO | MA BYĆ | UZASADNIENIE |
|---|---|---|
| Brak manifestu pluginu | `plugin.json`: name symetria, version 0.1.0, interface Legal | Import do ChatGPT.com; brak rejestracji MCP, aplikacji i serwerów |
| Brak manifestu zgodności repo | `.codex-plugin/plugin.json`: zgodne metadane, skills ./skills | Istniejący walidator marketplace wymaga obu manifestów; nie instaluje MCP |
| Brak metadanych skilla | `skills/symetria/agents/openai.yaml`: interface, products CHAT, allow_implicit_invocation true | Metadane UI i odkrywanie w ChatGPT.com |
| Brak logu skilla | `skills/symetria/LOG.md` | Wymagany przez walidator repo, odsyła do changelogu |
| Brak rejestru adaptacji | `changelog.md` | Jawny audyt zmian wymagany przez autora |
| Marketplace bez symetrii | `.agents/plugins/marketplace.json`: dodany wpis symetria, local ./plugins/symetria, AVAILABLE / ON_INSTALL, Legal | Wykrywanie pluginu przy imporcie marketplace w ChatGPT.com |

### 8. Zakres weryfikacji

Porównanie Git blob SHA skopiowanych plików ze źródłem pozwala potwierdzić integralność bez porównywania interpretacji. Niezależny sędzia wymaga osobnego, działającego połączenia MCP; plugin nie deklaruje równoważności kontroli heurystycznej z wynikiem Vertex. Wyniki testów źródłowych z dokumentacji nie są nowym pomiarem integracji ChatGPT.com.

### 9. Niezależna walidacja i dystrybucja skilla

**BYŁO:** wspólne CI walidowało manifest i limity skilla, lecz nie uruchamiało testów adaptera `symetria` ani nie pakowało jego plików. **MA BYĆ:** nowy workflow `.github/workflows/symetria.yml` uruchamiający osobno kontrolę manifestu, limity i metadane skilla, 25 identyfikatorów Git blob z powyższej tabeli, zgodność instrukcji i RULES.md, oryginalne testy heurystyki, pakowanie dokładnych śledzonych plików skilla do `skill.zip` i testy adaptera na rozpakowanym archiwum. **UZASADNIENIE:** techniczna weryfikacja przenośności i dystrybucji ChatGPT.com; nie modyfikuje innych pluginów, wspólnego CI, oryginalnego kodu ani kryteriów merytorycznych. ZIP nie zawiera `.env` ani rejestracji MCP. Testy nie zastępują rzeczywistej kontroli Vertex ani importu w ChatGPT.com.

Pierwszy przebieg wspólnego CI ([48062839541](https://github.com/elconcept/derecho-pl/actions/runs/48062839541)): manifest symetrii PASS, 132 znaki opisu, 30 wierszy treści, 1726 tokenów, brak błędów i ostrzeżeń walidacji skilla. Niezależna od Symetrii przyczyna czerwonego CI: skill `zawiadomienie-o-przestepstwie` (5767/5000 tokenów). Bez zmian w tym pluginie.
