# LOG - doc-intel-contract-pl

Historia ingerencji w skill (append-only). Nie jest logiem przetworzenia konkretnego dokumentu.

## 2026-12-01 - R01-R09, przywrocenie oryginalnego konwertera

- Zrodlo: dostarczony przez uzytkownika `doc-intel-contract-pl.zip` (SHA-256 `1a660df08bcee75dad56e744b59f29bb46681eb29f6794ed3616253222733076`), kontrakt 1.2.0, most 2.0.0. Stan bazowy: 228 PASS, 1 SKIP (brak pdf-inspector). Upstream przypiety do 7e15bbea11c2fb8862a965505d86a7d0de3fd92d.
- R01-R03: oryginalne `scripts/evidence.py`, `scripts/grounding_bridge.py`, `contract/normalizacja.cases.json`, `scripts/degeneracja.py`, `scripts/signature.py`, `contract/kategorie_pism.json` zachowane bez zmian bajtowych. Oryginalny plaski `blocks[]`, `doc_id`, `contract_version`, `source`, `gating` i `meta` sa kontraktem publicznym. Zachowano oba wymiary dowodu, mape offsetow, jednoznacznosc i bramke czlowieka. Pierwotne atrybucje, pomiary i specyfikacja sa zachowane jako historia; nie sa instrukcja uruchomienia starego OCR.
- R04: `normalize.py` przyjmuje MODEL przez nowy deterministyczny adapter `scripts/adapters/model_json.py` i dotychczasowy `vlm-html`. `model-json` wymaga oryginalnego pliku; SHA256 oryginalu jest `doc_id`. Roboczy zapis geometrii MODEL nie jest publicznym kontraktem. Dodatkowe pola `source.kind`, `coordinate_system`, `page_info`, `source_block_id`, `source_block_type`, `order`, `lines`, `table`, `visual_description`, `evidence_roles` sa zachowane jako rozszerzenia kompatybilne z pierwotnym schematem (bez zmiany wymaganych pol); opisy wizualne pozostaja oddzielone od tekstu doslownego. Brak confidence modelu: null, nie sztuczna liczba; kolejka review_required zachowana.
- R04/R06: `routing_gate.py`: klasyfikacja PDF przez PyMuPDF bez OCR, pelny mianownik, MODEL czyta kazda strone; oryginalne zabezpieczenia OOXML pozostaja. `split_packet.py`: algorytm i eksport zachowane, wejscie PDF wymaga kontraktu MODEL zwiazanego hashem i liczba stron. Usunieto wykonawcze ekstraktory `liteparse_extract.py`, `pdfi_extract.py`. Historyczne adaptery danych i ich testy pozostaja jako import juz istniejacych wynikow, nie uruchamiaja silnikow. Podpisy/pieczatki zachowano dowodowo.
- R05: usunieto `scripts/mask_for_model.py`, `scripts/pii_flags.py` i ich testy `test_mask_for_model.py`, `test_pii.py`. Usunieto `--no-pii`, wywolania PII, generowanie `redaction_candidates` i jego opcjonalna deklaracje schematu. Nie usunieto heurystyki podpisu/pieczatki ani danych z tekstu. Usunieto aktywne wspolne reguly maskowania. Dokumentacja/konstytucja otrzymala jawne ograniczone zmiany zgodnie z R04/R05; oryginalne historyczne spec i atrybucje pozostaja.
- R06: zachowane mechaniczne zasoby Dokumenty 0.2.0 dla PDF (renderowanie, podpisy, geometria, QA, MD, Drive, ZIP); oryginalny doc-intel-contract-pl jest jedynym aktywnym skillem. Przeniesiono dotychczasowy workflow PDF do references/model-pdf-workflow.md. Stage/seal wydaja kontrakt 1.2.0 i kontroluja go na podstawie tego samego zatwierdzonego odczytu. Zmiana kontraktu publicznego w assemblerze nie oslabia PDF QA. Brak bezposredniego dostepu sieciowego do klonu GitHub w kontenerze ograniczyl lokalne testy mechaniki PDF 0.2.0.
- R07: zachowano oryginalne testy niezwiazane z usunietymi funkcjami; `test_routing_gate.py` zmieniono na inspekcje MODEL, `test_split_packet.py` na obowiazkowe wejscie kontraktu. Dodano `test_model_json.py`: zgodnosc, brak maskowania, kotwica, typografia, wieloznacznosc, brak/zly bbox i strony, zwiazanie ze zrodlem, odtworzenie timestamp. Lokalny wynik pytest: 207 PASS; licznik 203 funkcji/metod uwzglednia parametryzacje w przebiegu (207). `quick_validate.py`: PASS. Testy deterministyczne nie sa niezaleznym evalem LLM ani pelnym przebiegiem MODEL na skanie.
- R08: niniejszy LOG rejestruje ingerencje, kolejne wpisy tylko inkrementalnie. Metodyka: kazda kolejna propozycja zmiany ma numer, bylo/jest/uzasadnienie/wplyw; zmieniac wylacznie zaakceptowane pozycje.
- R03/R07: test wspolnego kontraktu normalizacji w oryginalnym `citation-grounding` (Node.js, NORMALIZACJA_CASES wskazuje przywrocony plik) przeszedl 95/95. Kod groundingu pozostaje bez zmian.
- R09: manifesty 0.3.0; zachowano identyfikator pluginu model-document-converter dla istniejacego importu. Zmieniono sciezki testow i release.py do jedynego skilla doc-intel-contract-pl, opis w README, sprawdzanie JSON w tescie stage/seal (kontrakt, SHA256, cytat, wykrycie zmiany po zatwierdzeniu). Testy integracji assemblera dodane, nieuruchomione w lokalnym kontenerze z powodu braku klonu GitHub. Nie deklarujemy pelnego E2E ani synchronizacji marketplace.

## 2026-12-01 — CI / regresja

- Dodano zewnętrzny test E2E test_grounding_e2e.py oraz uruchamianie oryginalnych testów kontraktu, PDF, podpisów i pakowania w GitHub Actions. E2E wykorzystuje syntetyczny PDF i znany odczyt fixture; nie deklaruje inferencji MODEL ani dostawy Drive. Wyniki wykonania CI są w GitHub Actions, a zakres w `references/ci-validation.md` w korzeniu repozytorium.

## 2026-12-01 — korekta środowiska CI

- Pierwszy przebieg Actions 46756611514: Ubuntu dostarczyło font o innym SHA-256; przygotowanie Dokumentów zostało poprawnie zablokowane. CI pobiera dokładny pakiet Debian fonts-dejavu-core 2.37-8 z oficjalnego repozytorium i nadal używa niezmienionego prepare_font.py do weryfikacji SHA-256. Nie dodano fontu do repozytorium, nie zmieniono skilla ani kontroli QA.

## 2026-12-01 — weryfikacja CI i korekta odnośników historycznych

- Przebieg Actions 46756843783: kontrakt 207 PASS, regresja PDF/podpisów/pakowania 83 PASS, deterministyczny E2E 1 PASS, citation-grounding 95 PASS, zawiadomienie 9 PASS, walidacja marketplace PASS. Preflight wydania wykrył pięć nieaktualnych odnośników w historycznym `docs/SELF_EVALUATION.md` z 0.2.0. Przekierowano wyłącznie ich adresy do oryginalnych plików w przypiętym commicie ddfa5151219c2ae07ee2cfef7b8bf24fc8bf98f2. Bez zmiany instrukcji, kodu konwersji, reguł walidacji lub treści ustaleń historycznego raportu.

## 2026-12-02 — bramki długości przy walidacji wydania

- Zewnętrzny preflight `tools/release.py` stosuje tę samą politykę długości co walidator marketplace: maks. 500 wierszy i 5000 tokenów ciała bez frontmatter, description maks. 1024 znaki; zalecenia zgłaszane jako do weryfikacji. Przenośna kopia `tools/skill_limits.py` jest kontrolowana bajtowo w CI. Tokenizer referencyjny o200k_base, tiktoken 0.12.0. Nie zmieniono SKILL.md, pipeline konwersji ani kontraktu JSON.

## 2026-12-02 — jednolita nazwa ocr-konwerter (0.3.1)

- Na polecenie autora zmieniono identyfikator pluginu, jedynego skilla, oba katalogi, displayName/display_name, odwołania do skilla, manifesty, marketplace, ścieżki CI/testów/preflight oraz aktywną dokumentację na `ocr-konwerter`. Katalog wymagań `docs/model-konwerter` przeniesiono do `docs/ocr-konwerter`.
- Bez zmiany kontraktu Document Intelligence 1.2.0, formatu roboczych danych (w tym historycznych identyfikatorów schematów), logiki OCR, QA, bridge i evidence. Folder Drive `Konwerter` jest nazwą miejsca dostawy, nie skilla; nie zmieniono go. Zachowano oryginalne atrybucje, raporty i odwołania przypięte do historycznych commitów.
- Przeredagowano oba README na aktualne instrukcje. Dawna treść README jest zachowana w commicie 77256608cb9de604c0ef134f87b2b6ceacec00bf oraz poniżej w LOG. W SKILL.md tylko identyfikacja i aktualne odwołania, bez ingerencji w metodologię. Wadliwy description pozostawiono do osobnej akceptacji numerowanego diffu.
- Weryfikacja: wyniki aktualnego CI, nie deklaracje dawnych raportów.

### Poprzedni README projektu (zapis historyczny)

````markdown
# derecho-pl

Marketplace pluginów do pracy z dokumentami w ChatGPT i Codex.

## Założenia i niezależny audyt

Dla pluginu Dokumenty (wcześniej MODEL Konwerter) punktem odniesienia jest [specyfikacja wymagań produktu](https://github.com/elconcept/derecho-pl/blob/77256608cb9de604c0ef134f87b2b6ceacec00bf/docs/model-konwerter/ZALOZENIA.md), a zgodność sprawdza [macierz 45 kryteriów odbioru](https://github.com/elconcept/derecho-pl/blob/77256608cb9de604c0ef134f87b2b6ceacec00bf/docs/model-konwerter/KRYTERIA_ODBIORU.md). [Rejestr decyzji i rozbieżności](https://github.com/elconcept/derecho-pl/blob/77256608cb9de604c0ef134f87b2b6ceacec00bf/docs/model-konwerter/STAN_I_DECYZJE.md) oddziela wymagania użytkownika, obecne ograniczenia i wyniki audytów. Dokumenty opisują oczekiwane zachowanie; nie poświadczają pełnej zgodności wersji 0.2.0.

Raporty niezależne są w [katalogu audyt](https://github.com/elconcept/derecho-pl/tree/77256608cb9de604c0ef134f87b2b6ceacec00bf/audyt), w tym [audyt MODEL Konwerter 0.2.0](https://github.com/elconcept/derecho-pl/blob/77256608cb9de604c0ef134f87b2b6ceacec00bf/audyt/2026-11-27T03-25-01Z_v0.2.0/AUDYT_DERECHO_PL_0_2_0.md). Audytor powinien przypiąć commit i ocenić wymagania według tych dokumentów; instrukcje i deklaracje autora pluginu są materiałem do sprawdzenia.

## Pluginy

| Plugin | Wersja | Opis |
|---|---|---|
| [Dokumenty](https://github.com/elconcept/derecho-pl/tree/77256608cb9de604c0ef134f87b2b6ceacec00bf/plugins/model-document-converter) | 0.3.0 | PDF i obrazy → searchable PDF, zwarty MD, kontrakt Document Intelligence 1.2.0, LOG, raw |
| [Zawiadomienie o przestępstwie](https://github.com/elconcept/derecho-pl/tree/77256608cb9de604c0ef134f87b2b6ceacec00bf/plugins/zawiadomienie-o-przestepstwie) | 1.0.0 | Relacja pokrzywdzonego i zawiadomienie; jeden samodzielny skill, relacje w repo `elconcept/legal` |
| [Fundament weryfikacyjny](https://github.com/elconcept/derecho-pl/tree/77256608cb9de604c0ef134f87b2b6ceacec00bf/plugins/fundament-weryfikacyjny) | 0.2.1 | Ocena wejścia, routing pracy prawnej, mechaniczna weryfikacja cytowań i atak przeciwnika |

## Import do ChatGPT

W panelu administracyjnym Plugins → Add → Import marketplace wpisz:
- Source: https://github.com/elconcept/derecho-pl
- Path: pozostaw pusty
- Ref: main

Po imporcie udostępnij plugin i połącz Google Drive. [Dokumentacja OpenAI](https://help.openai.com/en/articles/20001504-importing-and-syncing-plugin-marketplaces-from-github).

## Codex

```sh
codex plugin marketplace add elconcept/derecho-pl --ref main
codex plugin add model-document-converter@derecho-pl
codex plugin add zawiadomienie-o-przestepstwie@derecho-pl
codex plugin add fundament-weryfikacyjny@derecho-pl
```

## Uruchomienie i testy konwertera

W dystrybucji GitHub font Unicode jest zależnością systemową. Z katalogu pluginu:

```sh
python -m pip install -r skills/doc-intel-contract-pl/requirements.txt
python skills/doc-intel-contract-pl/scripts/prepare_font.py --install
python -m unittest discover -s tests -v
python -m pytest -q skills/doc-intel-contract-pl/tests
```

Helper sprawdza przypięty SHA-256 fontu i odmawia zastąpienia go niezweryfikowanym zasobem. Do uruchomienia konwersji można także przekazać zweryfikowaną ścieżkę przez --font.

Dokumentacja: [kontrakt skilla](https://github.com/elconcept/derecho-pl/blob/77256608cb9de604c0ef134f87b2b6ceacec00bf/plugins/model-document-converter/skills/doc-intel-contract-pl/SKILL.md), [poprawki audytu](https://github.com/elconcept/derecho-pl/blob/77256608cb9de604c0ef134f87b2b6ceacec00bf/plugins/model-document-converter/docs/AUDIT_REMEDIATION.md), [licencje komponentów](https://github.com/elconcept/derecho-pl/blob/77256608cb9de604c0ef134f87b2b6ceacec00bf/plugins/model-document-converter/THIRD_PARTY_NOTICES.md).

## Testy zawiadomienia o przestępstwie

Testy regresyjne pilnują samodzielności skilla (brak odwołań do `shared/`, innych skilli i Basic Memory), kontraktu `SKILL.md`, istnienia wskazanych ścieżek, skryptów i evali. Z katalogu `plugins/zawiadomienie-o-przestepstwie`:

```sh
python -I -m unittest discover -s tests -v
```

## CI — regresja i E2E

[GitHub Actions](https://github.com/elconcept/derecho-pl/actions/workflows/regression.yml) uruchamia wszystkie istniejące zestawy testów po każdym pushu i w pull requestach, w tym test od syntetycznego skanu do finalnego ZIP i rzeczywistego citation-grounding. [Zakres i ograniczenia walidacji](https://github.com/elconcept/derecho-pl/blob/77256608cb9de604c0ef134f87b2b6ceacec00bf/references/ci-validation.md).

## Dodawanie kolejnych pluginów

Wzorzec organizacyjny: [Format plugina funkcyjnego](https://github.com/elconcept/derecho-pl/blob/77256608cb9de604c0ef134f87b2b6ceacec00bf/references/format-pluginu-funkcyjnego.md).

Dodaj katalog plugins/<nazwa>, jego plugin.json oraz wpis w .agents/plugins/marketplace.json. Nazwa katalogowa i nazwa manifestu muszą być zgodne. Nie umieszczaj danych pacjentów, dokumentacji spraw ani sekretów w repozytorium.

Import w rzeczywistym hoście wymaga osobnej weryfikacji. Raporty testów 0.2.0 dotyczą wydania archiwalnego; dystrybucja źródłowa wymaga przygotowania fontu zgodnie z instrukcją.
````

### Poprzedni README skilla (zapis historyczny)

````markdown
# doc-intel-contract-pl

Przywrocony oryginalny kontrakt Document Intelligence 1.2.0: typed blocks, bbox,
confidence-gating, dwie osie dowodu i most 2.0.0 do citation-grounding.
MODEL sam czyta PDF/skan; bez dodatkowego OCR, bez maskowania lub anonimizacji.
Stare adaptery tylko importuja istniejace dane. Zobacz [SKILL.md](https://github.com/elconcept/derecho-pl/blob/77256608cb9de604c0ef134f87b2b6ceacec00bf/plugins/model-document-converter/skills/doc-intel-contract-pl/SKILL.md),
[LOG.md](https://github.com/elconcept/derecho-pl/blob/77256608cb9de604c0ef134f87b2b6ceacec00bf/plugins/model-document-converter/skills/doc-intel-contract-pl/LOG.md), [atrybucje](https://github.com/elconcept/derecho-pl/blob/77256608cb9de604c0ef134f87b2b6ceacec00bf/plugins/model-document-converter/skills/doc-intel-contract-pl/references/atrybucja-upstream.md) i
[historie upstream](https://github.com/elconcept/derecho-pl/blob/77256608cb9de604c0ef134f87b2b6ceacec00bf/plugins/model-document-converter/skills/doc-intel-contract-pl/references/historia-upstream.md).

```bash
python scripts/normalize.py --engine model-json --source AKTA.pdf document.json --pretty > kontrakt.json
python scripts/grounding_bridge.py kontrakt.json --quotes cytaty.txt --pretty
python scripts/split_packet.py AKTA.pdf --contract kontrakt.json --pretty
python -m pytest -q tests
```

Kontrakt publiczny jest 1.2.0; `document.json` jest roboczym odczytem MODEL i geometria.
Licencja i atrybucja oryginalu: LICENSE i references/atrybucja-upstream.md.
````

## 2026-12-02 — odnośniki archiwalne

- W wyżej przytoczonych kopiach dawnych README zamieniono wyłącznie względne adresy odsyłaczy na adresy przypięte do pierwotnego commitu 77256608cb9de604c0ef134f87b2b6ceacec00bf. Dosłowna treść źródłowa jest dostępna w tym commicie. Zapobiega to fałszywym błędom preflight po przeniesieniu dokumentacji; nie zmieniono reguł sprawdzania linków.


## 2026-12-07 — znaczniki stron w Markdown (0.3.2)

- Domyślny profil `tagged_pages` emituje `==< dokument.pdf (Page x/y) >==` z nazwą źródła i numerem strony fizycznej. Zachowano opcjonalne `compact` i `legacy_pages`, reguły reorganizacji oraz oznaczanie pustych stron.
- Bez zmian w kontrakcie JSON 1.2.0, mechanice OCR i bramkach PDF. Testy obejmują składnię trzech profili i plik z finalnego ZIP-a.
