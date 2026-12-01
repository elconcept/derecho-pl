# Walidacja CI

Workflow `.github/workflows/regression.yml` jest uruchamiany bez filtrowania ścieżek przy każdym pushu (również po merge do main), zdarzeniu pull_request i merge_group. Można go także uruchomić ręcznie.

| Job | Zakres |
|---|---|
| Marketplace and skill contracts | Manifesty, tożsamość pluginów, składnia kodu i JSON/YAML, frontmatter, LOG.md |
| Dokumenty | Oryginalne testy kontraktu, routing, evidence, bridge, PDF QA, podpisy, pakowanie, E2E |
| Citation-grounding | Niezmieniony runner Node.js; NORMALIZACJA_CASES wskazuje tablicę producenta w doc-intel-contract-pl |
| Zawiadomienie | Istniejące testy niezależności, kontraktu, skryptów i evali |

## E2E

`plugins/model-document-converter/tests/test_grounding_e2e.py` bierze faktyczny syntetyczny PDF obrazowy bez warstwy tekstowej, przygotowuje rendery, przekazuje wcześniej znany odczyt/położenia z fixture jako wejście MODEL, dodaje niewidoczny tekst, wykonuje QA, stage i seal. Waliduje JSON odczytany z finalnego ZIP względem kontraktu 1.2.0, jego hash źródła, bloki i kotwicę, uruchamia oryginalny bridge i oryginalny CLI Node.js na cytacie prawdziwym oraz nieistniejącym. Porównuje też bajty raw oraz wygląd strony.

Test jest deterministyczny i nie wymaga sekretów. Obejmuje kompletną **mechaniczną** ścieżkę od PDF do weryfikatora. Nie jest testem niezależnej inferencji MODEL, automatycznego wyzwalania skilli w ChatGPT, autoryzacji MCP ani faktycznego zapisu na Drive. Te elementy wymagają osobnego środowiska hosta z uprawnieniami i zatwierdzonego zestawu ewaluacyjnego. Nie deklaruj ich jako PASS na podstawie tego CI.

Testy są przechowywane przy skillach; workflow uruchamia je w ich rzeczywistych lokalizacjach, bez kopiowania implementacji. Nie wyłączamy testów po niepowodzeniu innego zestawu (z wyjątkiem braku środowiska). Raporty JUnit są artefaktami CI. Dokumentacja formatu pluginu to wzorzec do rozwoju, a nie automatyczna redakcja metodologii.

### Font CI

Runner pobiera `fonts-dejavu-core_2.37-8_all.deb` z oficjalnego repozytorium Debiana; niezmieniony helper `prepare_font.py --source ... --install` wymaga oryginalnego przypiętego SHA-256. Font nie jest publikowany w repozytorium ani jako artefakt CI.
