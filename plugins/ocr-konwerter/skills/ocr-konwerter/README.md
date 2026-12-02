# ocr-konwerter

Konwertuj PDF i obrazy przez bezpośredni odczyt wizualny modelu. Wynik to przeszukiwalny PDF, Markdown, JSON kontraktu Document Intelligence 1.2.0 z geometrią źródła, LOG.md i niezmieniony oryginał. Zweryfikowany komplet jest dostarczany w ZIP i Google Drive zgodnie z instrukcją skilla.

Nie uruchamia zewnętrznych silników OCR, nie anonimizuje i nie ocenia prawnie treści. Zachowuje podpisy, pieczęcie i dane źródłowe. `document.json` jest roboczym odczytem i geometrią; publiczny JSON ma kontrakt 1.2.0. Most do `citation-grounding` wyznacza kotwice cytatów.

## Instrukcja

[SKILL.md](SKILL.md) · [Workflow](references/model-pdf-workflow.md) · [Kontrakt wydania](references/output-contract.md) · [Dostawa Google Drive](references/google-drive.md).

## Operacje deterministyczne

```bash
python scripts/normalize.py --engine model-json --source AKTA.pdf document.json --pretty > kontrakt.json
python scripts/grounding_bridge.py kontrakt.json --quotes cytaty.txt --pretty
python scripts/split_packet.py AKTA.pdf --contract kontrakt.json --pretty
python -m pytest -q tests
```

[Historia zmian](LOG.md) · [Atrybucja](references/atrybucja-upstream.md) · [Licencja](LICENSE).
