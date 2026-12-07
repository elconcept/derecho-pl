---
name: ocr-konwerter
description: >-
  Normalizuje bezposredni odczyt PDF i skanow przez MODEL do audytowalnego
  kontraktu Document Intelligence {block_type, bbox, text, confidence} 1.2.0.
  Confidence-gating kieruje niepewne bloki do przegladu czlowieka; typy blokow,
  bbox i block_id domykaja grounding cytatow (cytat przypisany do regionu dokumentu).
  Deterministyczna normalizacja (doc_id SHA256), bez dodatkowego OCR i bez
  anonimizacji. Zachowuje oryginal PDF, tworzy searchable PDF, MD, JSON i LOG.
  Uzywaj gdy: "znormalizuj OCR", "kontrakt dokumentu", "ktore bloki do przegladu",
  "confidence gating", "bbox do cytatu", "human-in-the-loop dla skanu",
  "podziel teczke", "rozbij akta na pisma", "przetworz PDF", "searchable PDF".
  Komplementarny do citation-grounding.
---

# ocr-konwerter - kontrakt wyjscia Document Intelligence

## Po co
Rozne formaty OCR/PDF nie daja same z siebie wspolnej, sprawdzalnej podstawy
cytowania. Ten skill sprowadza odczyt MODEL do JEDNEGO kontraktu, ktory odpowiada
na dwa pytania:

1. **Ktory fragment ma zobaczyc czlowiek?** - confidence-gating (Article III / AI Act art. 14).
2. **Gdzie w dokumencie jest ten cytat?** - bbox + block_id -> most do `citation-grounding`.

Zamkniety jest MODEL Mistral OCR 4, nie idea. Odtwarzamy kontrakt na wlasnym
kodzie - skladamy puzzle, nie wynajdujemy kola. Podpisy, pieczatki i dane
osobowe zachowaj w tresci; nie maskuj, nie anonimizuj.

## Odczyt i wydanie PDF

Dla PDF/obrazu obowiazkowo przeczytaj [workflow MODEL](references/model-pdf-workflow.md),
[API PDF](references/pdf-api.md), [kontrakt wydania](references/output-contract.md)
i [wiernosc tresci](references/content-fidelity.md). To mechanika plikow i kontroli
z referencji ocr-konwerter, nie osobny skill i nie alternatywny publiczny kontrakt.
MODEL czyta wszystkie rendery sam; skrypty tylko renderuja, mierza, wstawiaja
zatwierdzony tekst i sprawdzaja integralnosc. Nie uruchamiaj zadnego dawnego
silnika OCR. Przed praca sprawdz podpisy oryginalu; zachowaj raw bajtowo.
Roboczy `document.json` to ledger odczytu i geometrii MODEL. `scripts/normalize.py`
przeksztalca go do oryginalnego kontraktu 1.2.0; stage/seal wydaja ten kontrakt,
a nie robocza hierarchie stron. Markdown domyslnie oznacza strony fizyczne
tagiem `==< nazwa.pdf (Page x/y) >==`. W LOG pozostaja hashe, decyzje i kontrole.
Nie wymyslaj confidence: MODEL ma null, a oryginalna kolejka przegladu pozostaje.
Przy niepewnosci odczytu pokaz region i rozstrzygnij z uzytkownikiem. Nie finalizuj
bundle bez pelnego QA i zamknietych pytan. [Dostawa Drive](references/google-drive.md).

## Kontrakt (v1.2.0)

Wersja zyje w stalej `contract.CONTRACT_VERSION`; ten naglowek i przyklad ponizej
sa zakotwiczone testem `tests/test_dokumentacja_zakotwiczona.py` (D1).
```json
{
  "doc_id": "<sha256 wejscia>",
  "contract_version": "1.2.0",
  "source": {"path": "...", "engine": "opendataloader|pdftotext|chandra|gaius|vlm-html|pdf-inspector|liteparse|model-json", "engine_variant": "default|google_doc_ai|null", "pages": N},
  "blocks": [
    {"id": "b0001", "page": 1, "bbox": [x0,y0,x1,y1]|null,
     "block_type": "title|paragraph|table|list|equation|signature|stamp|figure|header|footer|unknown",
     "text": "...", "confidence": 0.0-1.0|null, "flags": ["partial","signature_suspected",...]}
  ],
  "gating": {
    "threshold": 0.85,
    "review_required": ["b0003"], "auto_approved": ["b0001"],
    "ungroundable": ["b0007"],
    "verdict": "ok|degraded|failed",
    "note": "...",
    "counts": {"total": 11, "review_required": 1, "auto_approved": 10, "ungroundable": 0}
  },
  "meta": {"created_at": "ISO-8601"}
}
```
- `bbox` znormalizowany 0-1 (przenosny miedzy DPI). Silnik bez bbox -> `null` + flaga `partial`.
- `confidence == null` (partial) -> **zawsze** do `review_required` (konserwatywnie; nie wiemy = czlowiek patrzy).

### Gating jest DWUOSIOWY (od 1.2.0)

Do 1.1.0 istniala jedna os - `confidence` silnika. To mieszalo dwa twierdzenia,
ktore moga sie rozjechac:

| os | pyta o | pole |
|---|---|---|
| PEWNOSC | czy silnik jest pewny odczytanych znakow | `review_required` / `auto_approved` |
| UGRUNTOWANIE | czy blok da sie WSKAZAC w dokumencie (ma bbox) | `ungroundable` |

Blok z `confidence: 0.99` i `bbox: null` jest pewny i **jednoczesnie niecytowalny**:
nie da sie go podswietlic ani przypiac do strony. Wersja 1.1.0 wpisywala go do
`auto_approved` i nikt sie nie dowiadywal.

`verdict` jest trojstanowy, slownictwem i kodami wyjscia zgodny z `routing_gate.py`
(`ok`/`degraded`/`failed` = `0`/`10`/`20`; stala `contract.GATING_EXIT`).
**Zero blokow = `failed`, nigdy `ok`** - bramka, ktora przy pustym wejsciu mowi
"nic do przegladu", przepuszcza dokument, ktorego nikt nie przeczytal.

## Warstwa dowodowa cytatu (`scripts/evidence.py`, od 2026-08-30)

Most do groundingu nie mowi juz "znalazlem / nie znalazlem". Kazdy cytat dostaje
dowod o **dwoch ortogonalnych osiach** plus pelny mianownik trafien.

| `kind` (rodzaj dowodu) | sila | znaczenie |
|---|---|---|
| `verbatim` | 4 | wystepuje w bloku bajt w bajt |
| `normalized` | 3 | wystepuje po normalizacji typograficznej; lokalizacja doslowna, ale **glify zrodla roznia sie od cytatu** |
| `observed` | 2 | jest w dokumencie, lecz nie w jednym bloku (granica blokow albo zbyt wiele trafien) |
| `derived` | 0 | brak lokalizacji doslownej; przypisanie do calosci |

| `resolution` (rozdzielczosc) | sila |
|---|---|
| `span` (zakres znakowy w bloku) | 4 |
| `block` | 3 |
| `page` | 2 |
| `document` | 1 |
| `none` | 0 |

Bramka `grounding_bridge.gate()` ma **trzy warunki naraz**: rodzaj, rozdzielczosc
oraz **jednoznacznosc**. Mocny dowod na piec roznych miejsc nie jest mocnym
dowodem na jedno - dlatego przy wiecej niz jednym trafieniu `anchor_resolved`
jest `null`, a wszystkie kandydatury leza w `evidence.anchors`. Wieloznacznosc
idzie do raportu, nigdy do auto-wyboru.

```bash
python scripts/grounding_bridge.py kontrakt.json --quotes cytaty.txt --pretty
python scripts/grounding_bridge.py kontrakt.json --quotes cytaty.txt --min-kind verbatim --min-resolution span
```
Exit `10` gdy cokolwiek nie przeszlo bramki (trojstan, nie cisza).

### Czego nauczyl nas polski PDF (zmierzone 2026-08-30)

Wersja 1.x mostu gubila cytaty po cichu, bo jej normalizacja nie znala znakow,
ktore polski PDF wstawia naprawde:

| znak | gdzie wystepuje | skutek w 1.x |
|---|---|---|
| `U+2011` dywiz nielamliwy | sygnatury akt (`II‑CSK 118/24`) | cytat NIE znaleziony |
| `U+00AD` miekki dywiz | wnetrze slow w justowanym akapicie | cytat NIE znaleziony |
| `U+2212` minus, `U+200B` zerowa szerokosc | tabele, wklejki | cytat NIE znaleziony |
| przeniesienie wyrazu (`apela-
cje`) | lamanie linii | znaleziony, ale bez zakresu |

Do tego `ł`/`Ł` **nie maja dekompozycji NFD**, a reszta polskich liter ma - klasyczne
"dziala dla osmiu z dziewieciu".
`evidence.normalize_with_map()` sklada NFC **grupami** (znak bazowy + laczace) i
zwraca mape offsetow, dzieki czemu zakres wraca na ORYGINALNE glify zrodla.
Fixture wierny zjawisku: `tests/fixtures/pismo_pl_typografia.sample.json`.

## Uzycie (CLI)
```bash
cd ocr-konwerter
python scripts/normalize.py --engine model-json --source AKTA.pdf document.json --pretty > kontrakt.json
python scripts/grounding_bridge.py kontrakt.json --quotes cytaty.txt --pretty
```
Exit `0` = schema-valid, `2` = blad wejscia/kontraktu. `model-json` zachowuje tekst,
strony, geometrie i identyfikatory, `doc_id` to SHA256 oryginalu. Oryginalny
`vlm-html` pozostaje formatem pomocniczym dla bezposredniego odczytu MODEL
([prompt](references/prompt_vlm_ocr_pl.md)); pozostale enumy/adaptery to WYLACZNIE
import juz istniejacych wynikow, nie instrukcja uruchamiania dawnych silnikow.

## Bramka routingu (PRZED odczytem) - `routing_gate.py`
Werdykt trojstanowy z pelnym mianownikiem i kodem wyjscia `0/10/20`.
```bash
python scripts/routing_gate.py AKTA.pdf --pretty
```
PDF: PyMuPDF sprawdza liczbe stron i obecnosc warstwy tekstowej, kieruje do MODEL.
Brak tekstu na czesci lub wszystkich stronach = degraded, nie dowod pustki.
Uszkodzenie/zaszyfrowanie lub brak mechanicznej inspekcji = failed. Nawet przy
`ok` MODEL czyta wszystkie strony. Oryginalna kontrola OOXML (uszkodzone czesci,
limity paczki, pelny mianownik) pozostaje niezalezna.

## Podzial teczki na pisma - `split_packet.py`
```bash
python scripts/split_packet.py TECZKA.pdf --contract kontrakt.json --pretty                 # exit 0/10/20
python scripts/split_packet.py strony.json --reguly contract/kategorie_pism.json
python scripts/split_packet.py TECZKA.pdf --contract kontrakt.json --eksport wynik/         # PDF per pismo, hash zrodla sprawdzany
```
Lokalnie, bez LLM. Decyzja per strona z jawnymi sygnalami (naglowek typu pisma,
formula "W imieniu RP", sygnatura w pierwszej linii, zmiana sygnatury, numer
strony, kontynuacja zdania, blok podpisow) - dowod w `page_decisions` jest
prawdziwy, bo silnik jest deterministyczny. Niezmienniki: kazda strona dokladnie
raz, pusta strona nie otwiera pisma, strona nieczytelna = `failed`, dwa sasiednie
pisma tej samej kategorii = dwa segmenty. Decyzje blisko progu i naglowki bez
sygnatury ida do przegladu (`degraded`).

Pomiar 2026-09-21 na teczkach zlozonych z publicznych orzeczen (granice znane z
konstrukcji; strojenie na dev, raport na odlozonym test): patrz "Status / roadmap".
Granica dowodu: teczki sa syntetyczne (tekst orzeczen dzielony na strony), bez
szumu OCR i bez pism stron (pozwy, pelnomocnictwa) - to nie jest pomiar na
prawdziwej teczce. **Na zeskanowanych aktach silnik mocno zaniza liczbe pism**
(przebieg 2026-09-21): protokoly, notatki i pisma organow nie maja struktury
orzeczenia, wiec sygnaly z tej listy na nich nie odpalaja. Wynik na aktach to
szkic granic do przejrzenia, nie podzial.

Pokrycie liczy sie od mianownika ZRODLA: sciezka PDF wymaga kontraktu MODEL
zwiazanego hashem z oryginalem i liczby fizycznych stron PDF; `split(pages, rules,
total_pages=N)` daje `failed`, gdy parser zwrocil mniej stron, niz ma plik.

## Miejsce w drabince PDF
`routing_gate -> MODEL -> ocr-konwerter -> [split_packet] -> {gating do czlowieka | citation-grounding}`.

## Granica governance (Article III)
Skill PRZYGOTOWUJE kolejke `review_required` i wspolrzedne cytatu. NIE dokonuje
akceptacji prawnej - to robi czlowiek. Confidence-gating to kolejka, nie werdykt
prawny. Tresc i dane osobowe pozostaja wierne zrodlu. Nie ma maskowania ani redakcji PII.

## Status / roadmap

Oryginalna historia, pomiary i atrybucja: [historia upstream](references/historia-upstream.md)
(zapis historyczny, nie instrukcja uruchamiania usunietych silnikow).
Aktualne zmiany i wyniki testow: [LOG.md](LOG.md).
## Czego NIE robi
- NIE uruchamia OCR poza bezposrednim odczytem MODEL.
- NIE wykonuje anonimizacji ani akceptacji prawnej.
- NIE wysyla dokumentow do dodatkowych uslug OCR.
- NIE ocenia merytorycznie tresci prawnej.

## Testy

**203 testow zielonych** (licznik metod/funkcji zakotwiczony w testach; faktyczny przebieg w LOG.md).
```bash
python -m pytest -q tests
```
Normalizacja i grounding: czysty Python 3.11+ stdlib. Mechanika PDF: wymagania w requirements.txt.

## Wspolne reguly ocr-konwerter

### Ochrona integralnosci
Zachowuj dane osobowe, podpisy, pieczatki i metadane widoczne w zrodle. Nie anonimizuj,
nie maskuj, nie usuwaj danych; nie wysylaj dokumentu do dodatkowego silnika OCR.
Zapis zweryfikowanego bundle na zlecony Google Drive nie zmienia udostepnienia.

### Operacje nieodwracalne i bramka czlowieka
Zachowuj oryginal bajtowo. Nie podpisuj, nie skladaj ani nie publikuj pisma
bez zatwierdzenia przez uprawnionego czlowieka. Przekazanie zleconego bundle
nie stanowi akceptacji prawnej ani zlozenia pisma.

### Zakres pluginu
Konwersja dokumentu i lokalizacja dowodow, bez merytorycznej oceny prawnej.
