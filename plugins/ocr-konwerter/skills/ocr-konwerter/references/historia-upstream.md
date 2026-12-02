# Historia upstream - nie jest aktywna instrukcja

## Status / roadmap (spec 001)
- **US1 (MVP, DONE 2026-07-01):** adaptery opendataloader+pdftotext, kontrakt, confidence-gating, walidacja schematu.
- **US2 (DONE):** flagi PESEL/NIP/REGON (checksum)/IBAN/email/dowod + redaction_candidates; signature/stamp=sensitive_block. Flaga dowodu z wykluczeniami (pilot anonimizacji 2026-08-31): serie LEX/PLH/PLB oraz trafienie po liczebniku rzymskim (sygnatura repertorium, np. "III CRN 100001") NIE flaguja; to samo odsianie obowiazuje w `mask_for_model.py`.
- **US3 T030 (DONE):** most `grounding_bridge.py` -> zadanie citation-grounding-pl; lokalizuje cytat w blokach i doklada `anchor_resolved {page,bbox,block_id}` (cytat -> region).
- **US3 T031 (DONE):** adapter Chandra (layout DOM, bbox 0-1, block conf = MIN linii).
- **US3 T032 (DONE):** `signature.py` - heurystyka podpisu/pieczatki (dol strony + krotki + low-conf); detektor vision wstrzykiwalny (opt-in). Potwierdzenie wizualne = krok operatora w runtime.
- **EXTRA T033 (DONE):** adapter `gaius` - OCR PATRONa (Gaius-Lex `/ocr/poll`), engine_variant default/google_doc_ai.
- **T034 (DONE 2026-08-05):** adapter `chandra` dopasowany do REALNEGO formatu Chandry 2 (plaska lista `{bbox,label,content-HTML}`, 19 etykiet, BEZ confidence -> wszystko do review) + guard cichej niekompletnosci (niepuste wejscie, 0 blokow = ValueError, nie exit 0).
- **T035 (DONE 2026-08-05, kontrakt 1.1.0):** silnik `vlm-html`. Szablon promptu
  `references/prompt_vlm_ocr_pl.md` zmusza dowolny VLM do emisji constrained HTML
  z atrybutami data-label i data-bbox - wzorzec Chandry - a adapter parsuje to
  do kontraktu. VLM etykietuje `signature` i `stamp` wprost, wiec podpis i
  pieczatka same laduja w redaction_candidates. Do tego `degeneracja.py`:
  detektor zapetlenia generacji, w normalize daje flage `degenerate_tail`
  i ostrzezenie na stderr.
- **T036 (DONE 2026-08-30, kontrakt 1.2.0, most 2.0.0):** warstwa dowodowa
  `evidence.py` - rodzaj dowodu x rozdzielczosc zamiast jednej liczby, mapa
  offsetow (zakres znakowy wracajacy na ORYGINALNE glify zrodla), bramki
  dystynktywnosci fail-empty z jawnym `match_count`, gating dwuosiowy z
  werdyktem trojstanowym. Do tego JEDEN DOM reguly normalizacji
  (`contract/normalizacja.cases.json`) czytany przez oba runtime'y - Python
  i `citation-grounding-pl` (Node), gdzie ta sama regula miala wlasna
  implementacje i **szesc z osmiu** tych samych luk. Inspiracja: warstwa
  proweniencji docling-graph (MIT/IBM) - wziete idee, nie zaleznosc.
- **229 testow zielonych** (contract+pii+grounding+chandra+chandra2+gaius+signature+vlm-html+degeneracja+evidence+konformancja+kotwica dokumentacji+liteparse+split_packet). Sciezka normalizacji zero-dep Python stdlib; `liteparse` tylko w ekstraktorze.
- **Pomiar OCR 2026-09-21 (liteparse, publiczny wyrok SN).** Odsetek blednych znakow:
  0,5% (skan 300 dpi), 1,3% (bez jawnego DPI), 3,5% (skan pogorszony). Znak `§`
  odzyskany 28/28, zero falszywych trafien.
- **Pomiar podzialu teczek 2026-09-21.** Teczki zlozone z publicznych orzeczen,
  30 na wariant, zbior test odlozony od strojenia. Dokladnie podzielone 80/90
  (skrzynka mieszana 28/30, sasiednie pisma tej samej kategorii 25/30, wyrok +
  uzasadnienie tej samej sprawy 27/30). Precyzja granic 0,95-1,0, czulosc 0,94-1,0.
- **Porownanie z Jevem 2026-09-21** (hostowany model, ktorego uzywa DocJev), te same
  90 teczek, nasze kategorie i polskie orzeczenia - nie reguly i dane autora DocJev.
  Samo pytanie "czy strona zaczyna nowe pismo": 63/90 dokladnie, precyzja 0,99,
  czulosc 0,91 (2 falszywe granice na 1720 kontynuacji). Z regula DocJev "segment on
  a category change or source-document boundary": 0/90 - kategoria strony myli sie
  (strony wyrokow oznaczone jako uzasadnienie), a kazda pomylka tnie teczke. Wniosek
  dla tego skilla: granice z pytania o granice, kategoria raz na pismo. Koszt 0,15 USD.
- **Czego pomiar nie dowodzi.** Zbior test uzyto dwa razy (druga wersja po jednej
  poprawce z testu jednostkowego; obie daly 80/90). Z blednych podzialow 3/10 wyszly
  ze statusem `ok`, wiec trojstan nie lapie jeszcze wszystkich wlasnych pomylek.
- **Bramka kotwicy dokumentacji** (`tests/test_dokumentacja_zakotwiczona.py`):
  SKILL.md jest CZYTANY i konfrontowany z kodem - wersja kontraktu, enum
  silnikow, obie tabele sil, kody wyjscia werdyktu, flagi CLI, sciezki plikow
  i liczba testow. Dziewiec mutacji sprawdzonych na czerwono, zero luk.
  Dokumentacja nie moze juz zdryfowac po cichu.

**Granica dowodu (stan 2026-08-05).** Testy dowodza, ze parser czyta format
zgodnie ze specyfikacja - nie dowodza, ze zywy model ta specyfikacje stosuje.
Fixture `vlm_html.sample.html` napisalismy sami, wiec sprawdza adapter, nie
posluszenstwo VLM. Fixture `chandra2.sample.json` odwzorowuje format odczytany
z upstreamu `chandra/output.py`, ale bez przebiegu na realnej Chandrze.
Zanim silnik `vlm-html` pojdzie na akta, potrzebny jest przebieg bojowy:
prawdziwy skan, prawdziwy model, porownanie ze zrodlem - zgodnosc formatu
mierzy sie cudzym czytnikiem.

Render skanu do obrazow przed silnikiem VLM (flatten AcroForm + dynamiczne DPI,
pypdfium2 opcjonalnie): przepis w `references/render_skanu_pl.md`. UWAGA:
walidacja podpisu kwalifikowanego (skill `waliduj-podpis-pdf-pl`) PRZED flatten.

Most do groundingu:
```bash
python scripts/normalize.py --engine opendataloader wyjscie.json > kontrakt.json
python scripts/grounding_bridge.py kontrakt.json --quotes cytaty.txt --pretty
# -> {items:[{quote, source_text, anchor_resolved:{page,bbox,block_id,span},
#             evidence, flags}], summary:{total, located_single, ambiguous,
#             unlocated, gate_passed}}   -> ground-citations.mjs
```

Governance: `.matematic/konstytucja.md` + `.matematic/spec/001-output-contract-mvp/`.

