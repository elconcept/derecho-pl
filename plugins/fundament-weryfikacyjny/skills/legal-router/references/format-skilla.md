# Format skilla

## Anatomia

```
<nazwa>/
├── SKILL.md                  # 1 skill = jeden workflow, 2-4 skille = pipeline
├── references/*.md           # doktryna ładowana na żądanie, nie do frontmatteru
|   └── SHARED-RULES.md       # SIATKA BEZPIECZEŃSTWA (varaverkko) - patrz niżej
├── agents/<nazwa>.md         # opcjonalnie: delegowalne etapy (np. weryfikator źródeł)
└── examples/                 # fixture'y + kryteria behawioralne
```

## Reguły, które czynią plugin dobrym

1. **SKILL.md mówi CO robić; SHARED-RULES.md pluginu jest siatką bezpieczeństwa.**
   `CLAUDE.md` w katalogu pluginu NIE ładuje się po instalacji, dlatego siatka siedzi
   w `SHARED-RULES.md`, a `scripts/shared-rules-sync.py --write` kopiuje ją na koniec
   każdego SKILL.md (bez kroku `--write` bramka daje BLOKADĘ). Jeśli
   poprawny wynik skilla zależy od tego, że guardrail z siatki ratuje błąd - wada
   jest w skillu; przenieś wiedzę do skilla. Siatka to polisa, nie mechanizm główny.
2. **Substancja ze źródła, nie z pamięci** - skill dziedzinowy wskazuje konektor
   (SAOS / ISAP / eu-sparql - dostępne na https://lex.xlap.pl/mcp) i tabelę podstaw 
   prawnych; ustawy, na których się opiera.
3. **Placeholdery sygnatur w przykładach** (`II CSK NN/RR`) albo realne sprawy jawnie
   oznaczone jako zweryfikowane.
4. **Jawny zakres ujemny** - plugin mówi, czego NIE pokrywa (wzór: SAOS nie indeksuje
   WSA/NSA;)
5. **Fixture'y przed publikacją** - co najmniej jeden „brudny" materiał ćwiczebny
   (sprzeczności jak w realnym zleceniu, bez ukrytej modelowej odpowiedzi) + lista
   kryteriów behawioralnych. To samo służy potem za test regresji.
6. **Konektor mcp lex obowiązkowy** zawiera tylko to, czego skille używają;
   pluginy czysto metodyczne (fundament) nie mają konektorów wcale.
