# derecho-pl

Marketplace pluginów do pracy prawnej i konwersji dokumentów w ChatGPT i Codex.

## Pluginy

| Plugin | Wersja | Zakres |
|---|---|---|
| [ocr-konwerter](plugins/ocr-konwerter) | 0.3.2 | Odczyt wizualny PDF i obrazów, przeszukiwalny PDF, Markdown, JSON z geometrią źródła, LOG i oryginał |
| [OCR Korektor](plugins/ocr-korektor) | 1.1.0 | Korekta ukrytej warstwy OCR skanów PDF bez zmiany obrazu; fizyczne BBox wierszy, grupy semantyczne, pola, skreślenia, Alt, Markdown i walidacja ekstrakcji |
| [Zawiadomienie o przestępstwie](plugins/zawiadomienie-o-przestepstwie) | 1.0.0 | Relacja pokrzywdzonego i zawiadomienie; relacje w repo `elconcept/legal` |
| [Fundament weryfikacyjny](plugins/fundament-weryfikacyjny) | 0.2.5 | Ocena i weryfikacja pracy prawnej, subsumpcja, humanizer, adeu-docx i [recenzja Marko](plugins/fundament-weryfikacyjny/skills/marko-recenzent/SKILL.md) |
| [Pisma procesowe](plugins/pisma-procesowe) | 0.1.1 | Pozew, zażalenie, humanizer i redline DOCX |

## Import do ChatGPT

W panelu administracyjnym Plugins → Add → Import marketplace wpisz:
- Source: https://github.com/elconcept/derecho-pl
- Path: pozostaw pusty
- Ref: main

Po imporcie udostępnij pluginy; dla `ocr-konwerter` połącz Google Drive. [Dokumentacja importu OpenAI](https://help.openai.com/en/articles/20001504-importing-and-syncing-plugin-marketplaces-from-github).

## Codex

```sh
codex plugin marketplace add elconcept/derecho-pl --ref main
codex plugin add ocr-konwerter@derecho-pl
codex plugin add ocr-korektor@derecho-pl
codex plugin add zawiadomienie-o-przestepstwie@derecho-pl
codex plugin add fundament-weryfikacyjny@derecho-pl
codex plugin add pisma-procesowe@derecho-pl
```

## ocr-konwerter

Jeden plugin, jeden skill: [ocr-konwerter](plugins/ocr-konwerter/skills/ocr-konwerter/SKILL.md).
Model odczytuje obrazy stron; skrypty wykonują operacje na plikach, kontrolę geometrii i integralności oraz tworzą zweryfikowany bundle. Kontrakt JSON 1.2.0 współpracuje z `citation-grounding`.

Z katalogu pluginu:

```sh
python -m pip install -r skills/ocr-konwerter/requirements.txt -r skills/ocr-konwerter/requirements-signatures.txt -r tools/requirements-skill-audit.txt
python skills/ocr-konwerter/scripts/prepare_font.py --install
python -m pytest -q skills/ocr-konwerter/tests
python -m pytest -q tests
```

Helper wymaga fontu o przypiętym SHA-256; przygotowanie środowiska opisuje [CI](references/ci-validation.md). Można też wskazać zweryfikowany font przez `--font`.

[Instrukcja skilla](plugins/ocr-konwerter/skills/ocr-konwerter/README.md) · [Wymagania produktu](docs/ocr-konwerter/ZALOZENIA.md) · [Kryteria odbioru](docs/ocr-konwerter/KRYTERIA_ODBIORU.md) · [Licencje i atrybucja](plugins/ocr-konwerter/THIRD_PARTY_NOTICES.md).

## CI

[Regression and E2E](https://github.com/elconcept/derecho-pl/actions/workflows/regression.yml) uruchamia testy po każdym pushu, w pull requestach i po merge. [Zakres testów, ograniczenia i polityka długości skilli](references/ci-validation.md).

Lokalna walidacja marketplace:

```sh
python -m pip install -r scripts/requirements-skill-audit.txt
python -m unittest discover -s scripts/tests -v
node scripts/check-marketplace.mjs
python scripts/check-skills.py
```

Testy zawiadomienia z katalogu `plugins/zawiadomienie-o-przestepstwie`:

```sh
python -I -m unittest discover -s tests -v
```

## Organizacja

[Format plugina funkcyjnego](references/format-pluginu-funkcyjnego.md). Każdy skill ma `SKILL.md`, `agents/openai.yaml` i inkrementalny `LOG.md`. Nazwa katalogu i frontmatter muszą być zgodne. Jednoskillowy `ocr-konwerter` ma wspólną nazwę pluginu i skilla.

Wszystkie propozycje zmian treści skilli wymagają numerowanego diffu i akceptacji autora. Nie publikuj akt spraw ani sekretów.

Historia: `LOG.md` poszczególnych skilli; raporty niezależne w [audyt/](audyt/).
