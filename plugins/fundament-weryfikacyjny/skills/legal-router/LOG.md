# LOG — legal-router

## 2026-12-01 — import oryginału do Fundamentu weryfikacyjnego 0.2.0

- Źródło: przesłane przez autora archiwum `legal-router(1).zip` (SHA-256 `9b00f7d824de66e0395c8764ac83599c50b7a51ac3aa9f2f945e90c0a6f14eb6`).
- `SKILL.md` oraz wszystkie cztery pliki `references/` pozostawiono bajtowo identyczne; Git blob instrukcji `f43d9eb55e294b0fa95f0713498cb7192763d3d3`. Pominięto wyłącznie techniczne metadane macOS. Dodano niniejszy LOG.
- Frontmatter odczytany; description 1516 znaków, 144 wiersze SKILL.md, 7445 znaków treści. Description przekracza obowiązującą bramkę CI 1024 znaków. Nie skracano opisu i nie osłabiano walidatora. Zachowano oryginał na wyraźne polecenie importu; korekta opisu, spójności nazw (m.in. input-sufficiency/intake-sufficiency i atak-przeciwnika/atak-przeciwnika-pl) oraz powiązań workflow wymaga numerowanego diffu i akceptacji autora.
- Nie przeprowadzono evali zachowania LLM. Nie deklarujemy dostępności pozostałych wymienianych przez skill komponentów ani pełnej orkiestracji.

## 2026-12-02 — uzupełnienie metadanych agenta (0.2.2)

- Dodano `agents/openai.yaml` z nazwą wyświetlaną, krótkim opisem, promptem wskazującym rzeczywisty identyfikator skilla i `allow_implicit_invocation: true`. Zmieniono wyłącznie odwołanie do skilla `dokumenty` na `ocr-konwerter` w description. Pozostałe instrukcje i mechanizm routingu niezmienione.

## 2026-12-07 – zgodność z limitem pakietu

Szczegóły przeniesiono do linkowanego pliku w references; zasady pozostają dostępne przy odpowiednim kroku.
