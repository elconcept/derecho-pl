# LOG — atak-przeciwnika-pl

## 2026-12-01 — import oryginału do Fundamentu weryfikacyjnego 0.2.0

- Źródło: przesłane przez autora archiwum `atak-przeciwnika.zip` (SHA-256 `5ea36029ee2a8899edc15cd9d0318351b2c376ad6c241518717da628daa9b48a`).
- `SKILL.md` pozostawiono bajtowo identyczny (Git blob `0108376dcd7623078e522af9cdff4a372089add4`); zachowano oryginalną atrybucję, licencję i metadane. Katalog nosi nazwę zgodną z polem `name`: `atak-przeciwnika-pl`.
- Pominięto wyłącznie techniczne metadane macOS (`.DS_Store`, `__MACOSX/`). Dodano niniejszy LOG.
- Frontmatter odczytany; description 872 znaki, 228 wierszy SKILL.md, 12382 znaki treści. Przekroczony preferowany limit 5000 znaków. Nie redagowano instrukcji ani nie zmieniano nazw powiązanych skilli; ewentualne korekty wymagają numerowanego diffu i akceptacji autora.
- Nie przeprowadzono evali zachowania LLM. Sam import nie potwierdza pełnej orkiestracji.

## 2026-12-02 — korekta nazwy i zasad pomiaru (0.2.1)

- Na polecenie autora przywrócono nazwę katalogu z oryginalnego archiwum: `atak-przeciwnika`; pole `name` zmieniono z `atak-przeciwnika-pl` na `atak-przeciwnika`. To jedyna zmiana w `SKILL.md`. Description, ciało, metadane, atrybucja i licencja pozostały bez zmian. Poprzednie wpisy LOG i historyczne nazwy źródeł pozostają zachowane.
- Nowa polityka długości: hardgate ciała bez frontmatter 500 wierszy i 5000 tokenów, description 1024 znaki; zalecenia opis 150 znaków (do 250, gdy konieczne) i ciało 150 wierszy. Przekroczenie zalecenia jest do weryfikacji, nie FAIL. Wcześniejszy pomiar 5000 znaków i całkowitej długości pliku nie jest obowiązującym limitem. Nie skracano treści. Szczegóły: `references/ci-validation.md` w korzeniu repozytorium.

## 2026-12-02 — uzupełnienie metadanych agenta (0.2.2)

- Dodano `agents/openai.yaml` z nazwą wyświetlaną, krótkim opisem, promptem wskazującym rzeczywisty identyfikator skilla i `allow_implicit_invocation: true`. SKILL.md i metodologia bez zmian.
