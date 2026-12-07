---
name: redline-docx
description: Redlining polskich umow i pism w .docx z natywnymi Word Track Changes - bez niszczenia formatowania OOXML. Czyta .docx do Markdown (CriticMarkup) dla LLM, aplikuje zmiany jako sledzone (w:ins/w:del) + komentarze, i robi sanitize przed wyslaniem (strip metadanych autora, last-modified-by, rsid, timestampy - RODO przy wysylce pisma). Silnik = adeu (MIT). Use when the user wants to nanosic poprawki w umowie/pismie .docx, zrobic redline/tryb sledzenia zmian, czytac docx dla LLM bez utraty formatowania, przygotowac pismo do wyslania (usunac metadane autora z Worda), porownac dwie wersje .docx, lub mentions track changes / sledzenie zmian / redline / .docx / DOCX.
---

# Redline DOCX po polsku

Wrapper nad **adeu** - dwukierunkowy konwerter miedzy `.docx`
a Markdown (CriticMarkup), z aplikacja zmian z powrotem do `.docx`. Robi to,
czego `python-docx` NIE potrafi: wstrzykuje **natywne Word Track Changes**
(`w:ins`/`w:del`) i komentarze, zachowujac formatowanie, fonty i marginesy.

## Wymagania

`uv` (jezeli brak: `pip install uv`). adeu pobiera sie samo przy pierwszym uzyciu.

> **🔴 WERSJA PRZYPIETA: `adeu==1.30.0` (zmierzone 2026-08-24).** Wszystkie komendy
> nizej wolaja `uvx --from adeu==1.30.0 adeu`, nie gole `uvx adeu`. Powod nie jest
> kosmetyczny: **adeu 1.31.0 (2026-08-03) przypiela sie twardo do `fastmcp[apps]==4.0.0b1`**
> - bety frameworka pod nowy spec MCP 2026-07-28 - i kazde wydanie od tamtej pory
> (do 3.0.0 z 2026-08-22) jest **nieosiagalne dla `uvx` bez `--prerelease=allow`**.
> Gole `uvx adeu` nie wybuchalo: cicho rozwiazywalo do 1.30.0 i konczylo exit 0, a
> SKILL.md deklarowal 1.7.5 - trzy rozne wersje w jednym skillu, zero sygnalu.
> To klasa cichej awarii - narzedzie konczy sie sukcesem, a uruchamia co innego, niz
> deklaruje dokumentacja. Ta sama regula pinu obowiazuje przy `@firecrawl/anydoc`.
>
> **Podniesienie pinu = swiadoma decyzja**, nie efekt uboczny. Stan 2026-11-10: adeu 3.2.1
> deklaruje `fastmcp[apps]<4,>=3.4.7` (metadane PyPI), wiec bariera bety wyglada na zdjeta.
> Smoke 2026-11-13 na 3.2.2: 30/30 OK; na 1.30.0: UWAGI 3 (numery list, `-o` bez `--page`, brak komunikatu
> na stderr - wszystkie trzy poprawione w 3.2.2 po naszym zgloszeniu). Konkretna potrzeba podniesienia pinu
> juz jest (numeracja postanowien); warunek: tydzien bez poprawek 3.2.x, `scripts/smoke_adeu.py` i świadoma decyzja o aktualizacji.
> Powierzchnia CLI 1.30.0 (zweryfikowana): `extract`, `init`, `diff`, `apply`,
> `accept-all`, `markup`, `sanitize`, `help`.

## Safety Tiers (KRYTYCZNE)

Przed wykonaniem każdej operacji ustal tier i zastosuj regułę:

| Tier | Operacje | Reguła |
|------|----------|--------|
| **R - Read-only** | `extract` (czytanie .docx), `skan_placeholder.py`, `memo_negocjacyjne.py` (pisza tylko nowe pliki raportu/memo) | Bez potwierdzenia. Wykonaj od razu. |
| **M - Mutating** | `apply`, `diff`, `apply --live` | Pokaż użytkownikowi proponowane zmiany. Czekaj na potwierdzenie słowne. |
| **D - Destructive** | `sanitize --accept-all` (akceptuje wszystkie zmiany nieodwracalnie) | Użytkownik musi wpisać dosłownie: **"potwierdzam"** zanim wykonasz. |

---

## Workflow (5 krokow)

### 0. Zdobadz ORYGINAL (nie rekonstruuj z PDF)

Redline pokazuje **roznice miedzy baza a wersja docelowa**. Baza musi byc plikiem
edytowalnym **od kontrahenta**. Rekonstrukcja z PDF (pdftotext -> pandoc -> docx)
wstrzykuje artefakty konwersji - podwojne spacje, inne lamanie akapitow, zgubione
pogrubienia - ktore w Wordzie wygladaja identycznie jak nasze propozycje
merytoryczne. Kontrahent nie odrozni jednych od drugich, a "akceptuj wszystkie"
wciaga nasze artefakty do tresci umowy.

**Masz tylko PDF? Popros o wersje edytowalna.** Jesli naprawde nie da sie jej
zdobyc - dostarcz liste zmian jako osobne pismo z odeslaniami `§ ust. lit.`,
NIE jako track changes na podrobionej bazie.

`.odt` / `.doc` -> `.docx` (adeu czyta tylko `.docx`):

```bash
soffice --headless --convert-to docx --outdir KATALOG PLIK.odt
```

Windows: `"/c/Program Files/LibreOffice/program/soffice.exe"`. Pandoc do tej
konwersji **nie nadaje sie** - gubi formatowanie oryginalu, czyli wprowadza ten
sam szum co rekonstrukcja. Bramka routingu `doc-intel-contract-pl` kieruje `.odt`
na szczebel `1.5/anydoc`, ale anydoc daje markdown - do redline ta sciezka nie
prowadzi.

Lekcja z praktyki: redline na bazie zrekonstruowanej z PDF daje w Wordzie szum
konwersji nieodroznialny od propozycji merytorycznych.

### 1. Czytaj - .docx do Markdown dla LLM

```bash
uvx --from adeu==1.30.0 adeu extract umowa.docx --page all -o umowa.md
```

> **`--page all` jest obowiazkowe.** Bez niego `extract -o` zapisuje tylko strone 1
> (syntetyczna strona ok. 19 tys. znakow, nie strona Worda) i konczy sie kodem 0.
> Zmierzone 2026-11-10 na 1.30.0: 39 z 600 paragrafow. Jedyny slad to baner
> `Page 1 of N` na gorze pliku. Zgloszenie: zespol Adeu.

Zwraca czysty Markdown (+ opcjonalny Semantic Appendix: defined terms, cross-references,
typos). LLM pracuje na semantyce, nie na surowym OOXML - kilkukrotnie mniej tokenow
niz wrzucenie pliku w postaci binarnej.

### 2. Przygotuj liste zmian - edits.json

Format to lista obiektow `modify` (search-and-replace na tekscie, NIE na pozycji):

```json
[
  {
    "type": "modify",
    "target_text": "sad wlasciwy dla siedziby Zleceniodawcy",
    "new_text": "Sad Arbitrazowy przy KIG w Warszawie",
    "comment": "Proponuje arbitraz zamiast sadu powszechnego."
  }
]
```

`target_text` musi byc jednoznaczny - adeu blokuje niejednoznaczne dopasowania
ZANIM dotkna pliku (bramka walidacji). Jezeli fragment wystepuje kilka razy,
doprecyzuj kontekst.


## Kroki 2a–4 i materiały

Przed zastosowaniem zmian odczytaj [instrukcję negocjacji, aplikowania zmian, kontroli placeholderów i sanitizacji](references/workflow-docx.md). [Ograniczenia i atrybucja](references/ograniczenia-i-atrybucja.md) opisują wersję adeu, testy i niewłączony drugi silnik.

Jeśli host nie ma wykonania plików lub przypiętego adeu, przygotuj listę propozycji i precyzyjne kotwice do dokumentu. Nie przedstawiaj jej jako pliku DOCX z Word Track Changes. Jeśli dostępne narzędzie potrafi zachować natywne Track Changes i przejść te same kontrole, możesz użyć go po uwzględnieniu powyższych tierów.

## Wspólne reguły przy pracy z dokumentami

Te reguły obowiązują w każdym skillu tej wtyczki, także gdy sam skill milczy. Są skopiowane do każdego skilla, więc działają zarówno po instalacji całej wtyczki, jak i pojedynczego skilla.

Plugin obsługuje dokumenty: konwersję do Markdown, redlining .docx i anonimizację danych osobowych. Część operacji dotyka danych wrażliwych, więc reguła ochrony danych jest tu pierwsza.

### Ochrona danych

- **Anonimizacja przed wysyłką** - gdy dokument zawiera dane osobowe, oczyść je lokalnie (skill `let-it-be`), zanim treść trafi do modelu. Dane osobowe nie powinny wychodzić do API. To zasada minimalizacji (RODO).
- **Metadane przy wysyłce** - redlining .docx czyści też metadane autora; sprawdź je przed przekazaniem pliku na zewnątrz.
- **Próg poufności** - materiał objęty tajemnicą lub szczególnie wrażliwy oceniaj osobno, czy w ogóle wnosić do narzędzia. Przy wątpliwości nie przekazuj.

### Operacje nieodwracalne

Niektóre operacje są nieodwracalne (anonimizacja w trybie nieodwracalnym, zaakceptowanie wszystkich zmian w .docx). Skille oznaczają je jawnie - wykonuj je dopiero po potwierdzeniu przez człowieka.

### Bramka człowieka

Wynik to projekt. Nic nie zostaje wysłane ani złożone, zanim sprawdzi to uprawniony człowiek. Plugin przygotowuje plik, nie wykonuje aktu wysyłki.

### Zakres pluginu

Plugin daje narzędzia na dokumentach (konwersja, redline, anonimizacja, akta i chronologia). Nie ocenia treści prawnej. Weryfikację cytatu wobec źródła prawa daje plugin „fundament weryfikacyjny”; `chronologia-stanowiska-pl` sprawdza tylko, czy cytat stoi na wskazanej stronie akt.
