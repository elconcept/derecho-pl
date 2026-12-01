# doc-intel-contract-pl

Przywrocony oryginalny kontrakt Document Intelligence 1.2.0: typed blocks, bbox,
confidence-gating, dwie osie dowodu i most 2.0.0 do citation-grounding.
MODEL sam czyta PDF/skan; bez dodatkowego OCR, bez maskowania lub anonimizacji.
Stare adaptery tylko importuja istniejace dane. Zobacz [SKILL.md](SKILL.md),
[LOG.md](LOG.md), [atrybucje](references/atrybucja-upstream.md) i
[historie upstream](references/historia-upstream.md).

```bash
python scripts/normalize.py --engine model-json --source AKTA.pdf document.json --pretty > kontrakt.json
python scripts/grounding_bridge.py kontrakt.json --quotes cytaty.txt --pretty
python scripts/split_packet.py AKTA.pdf --contract kontrakt.json --pretty
python -m pytest -q tests
```

Kontrakt publiczny jest 1.2.0; `document.json` jest roboczym odczytem MODEL i geometria.
Licencja i atrybucja oryginalu: LICENSE i references/atrybucja-upstream.md.
