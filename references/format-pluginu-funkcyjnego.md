# Format plugina funkcyjnego

Anatomia plugina „per funkcja" (fundament-weryfikacyjny, ocr-konwerter, jakosc-tresci, orzecznictwo-zrodla) -
wzorzec do rozbudowy tego marketplace o kolejne bundle i do skill-packów.
Zaadaptowany z formatu 24 plugarów `akunikkola/claude-for-legal-finland` (MIT), który
z kolei odwzorowuje `anthropics/claude-for-legal`.

## Anatomia (co zawiera jeden plugin)

```
<funkcja>/
├── /skills/<nazwa>/SKILL.md            # 2-4 skille, każdy = jeden workflow
│   ├── references/*.md                 # doktryna ładowana na żądanie, nie do frontmatteru
│   └── RULES.md                        # SIATKA BEZPIECZEŃSTWA (varaverkko) - patrz niżej
├── /agents/<nazwa>.md                  # opcjonalne: delegowalne etapy (np. weryfikator źródeł)
├── examples/                           # przykładowe workflows i pipepliny z weryfikacją i z realnym outputem bez ukrytej odpowiedzi
├── tests/                              # fixtures i testy w 100% powtarzalne i z weryfikowalnym rezultatem
├── .claude-plugin/plugin.json          # nazwa kebab-case, semver, opis bez "cyfra,cyfra"
└── .agents/plugins/marketplace.json    # definicja pluginu w marketplace (nazwa kebab-case, semver, opis bez "cyfra,cyfra")
```

## Reguły, które czynią plugin dobrym

1. **SKILL.md mówi CO robić; RULES.md jest siatką bezpieczeństwa.**
   `AGENTS.md` w katalogu pluginu NIE ładuje się po instalacji, dlatego siatka siedzi
   w `RULES.md`, a `scripts/shared-rules-sync.py --write` kopiuje ją na koniec
   każdego SKILL.md (bez kroku `--write` bramka daje BLOKADĘ). Jeśli
   poprawny wynik skilla zależy od tego, że guardrail z siatki ratuje błąd - wada
   jest w skillu; przenieś wiedzę do skilla. Siatka to polisa, nie mechanizm główny.
2. **Substancja ze źródła, nie z pamięci** - skill dziedzinowy wskazuje konektor
   (SAOS / ISAP / eu-sparql) i tabelę podstaw prawnych; ustawy, na których się opiera,
   dopisuje do rejestru [`../seuranta/ustawy.json`](../seuranta/ustawy.json)
3. **Placeholdery sygnatur w przykładach** (`II CSK NN/RR`) albo realne sprawy jawnie
   oznaczone jako zweryfikowane (wzór spoza tego repo: lokalny skill `kio-grounding-pl`
   znakuje sprawę KIO 1564/18 pełnym id SAOS - tego pliku tu nie ma, sam wzorzec warto powtórzyć).
   Realistyczne fikcyjne sygnatury wyciekają do outputów - patrz
   [`styl-cytatu.md`](styl-cytatu.md).
4. **Jawny zakres ujemny** - plugin mówi, czego NIE pokrywa (wzór: SAOS nie indeksuje
   WSA/NSA; skill podatkowy nie podaje stawek z pamięci).
5. **Fixture'y przed publikacją** - co najmniej jeden „brudny" materiał ćwiczebny
   (sprzeczności jak w realnym zleceniu, bez ukrytej modelowej odpowiedzi) + lista
   kryteriów behawioralnych. To samo służy potem za test regresji.
6. **Konektor obowiązkowy** - wtyczka MCP portal lex.xlap.pl/mcp niesie niezbędne 
   konektory dla modeli językowych. Ten marketplace jej nie niesie, zaklada ze 
   jest dodana przez usera. 

## Checklist nowego plugina (bramka przed merge)

- [ ] `plugin.json` zgodny z manifestem (`node scripts/check-marketplace.mjs` zielony)
- [ ] RULES.md w kazdym skillu obecny
- [ ] skille przechodzą `skill-audit --marketplace`
- [ ] ustawy cytowane przez skille dopisane do `seuranta/ustawy.json`
- [ ] przykłady: placeholdery NN/RR albo realne sprawy ze wskazaniem na konkretne dokumenty 
- [ ] fixture + i testy e2e w `tests/`
- [ ] sekcja „Czego NIE robi" w każdym SKILL.md
