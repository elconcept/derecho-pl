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

## Polityka długości skilli (decyzja autora z 2026-12-02)

Hardgate, niezależne warunki (przekroczenie któregokolwiek oznacza FAIL):

- Ciało SKILL.md po zamykającym delimiterze YAML: maksymalnie 500 wierszy i 5000 tokenów. Frontmatter (w tym description i metadata) nie wchodzi do żadnego z tych liczników.
- Description: maksymalnie 1024 znaki Unicode w wartości po sparsowaniu YAML.

Dobre praktyki (nie blokują CI):

- Description: cel do 150 znaków; 151–250 tylko, gdy dłuższy opis jest potrzebny; powyżej 250 oznaczenie do weryfikacji. Przedział 151–250 także wymaga sprawdzenia zasadności, nie FAIL.
- Ciało: do 150 wierszy; powyżej 150 oznaczenie DO WERYFIKACJI.
- Liczba znaków ciała jest wyłącznie statystyką. Nie istnieje hardgate 5000 znaków ani przelicznik znaków na tokeny.

Pomiar jest wykonywany na pełnej treści UTF-8 ciała, bez obcinania białych znaków. Wiersze liczy Python splitlines (bez sztucznego wiersza za końcowym znakiem nowej linii), znaki liczy len, tokeny liczy tiktoken 0.12.0, jawne kodowanie o200k_base, encode_ordinary. To deterministyczny tokenizer referencyjny do audytu; nie twierdzimy, że jego wynik jest dokładnym licznikiem każdego modelu. Niedostępny tokenizer oznacza błąd walidacji, nie przybliżony pomiar.

Walidator źródłowy: scripts/skill_limits.py; przenośna kopia w tools/skill_limits.py pluginu Dokumenty pozwala zachować samodzielny preflight wydania. Test CI sprawdza ich identyczność bajtową. Zależności: scripts/requirements-skill-audit.txt (kopia w tools/requirements-skill-audit.txt). Zestaw scripts/tests/test_skill_limits.py sprawdza granice, rzeczywiste kodowanie, wyłączenie frontmatter i nieblokujące ostrzeżenia.

Uruchomienie lokalne z korzenia repo:

```sh
python -m pip install -r scripts/requirements-skill-audit.txt
python -m unittest discover -s scripts/tests -v
python scripts/check-skills.py
```

Audyt nie redaguje skilli automatycznie. Proponowane zmiany treści i opisu nadal wymagają numerowanego diffu, uzasadnienia i akceptacji autora. Wszelkie ingerencje odnotowuje się inkrementalnie w LOG.md odpowiedniego skilla.
