## Ograniczenia

- Live MS Word tylko Windows + zainstalowany Word (backend Python).
- `target_text` na dopasowaniu tekstu - przy duplikatach trzeba kontekstu.
- Numeracja automatyczna Worda nie przechodzi do Markdown: kazdy punkt listy dostaje `1.`
  (zmierzone 2026-11-10 na syntetycznej liscie, 1.30.0 i 3.2.1; poprawione w 3.2.2). Dopoki pin
  stoi na 1.30.0: nie wskazuj postanowien po numerze z `extract` i nie sprawdzaj nim odeslan typu
  "ust. 2". `apply` numeracje zachowuje.
- adeu to narzedzie wspomagajace, NIE zastepuje weryfikacji przez prawnika.
- Silnik zewnetrzny (adeu, Dealfluence) - przy kazdej zmianie wersji uruchom
  `python scripts/smoke_adeu.py --wersja X.Y.Z` (dluga syntetyczna umowa, zmiana w ostatnim
  paragrafie, kod 0 = OK, 10 = UWAGI, czyli znane ograniczenia wersji, 20 = BLOKADA).
  Kontrola pozytywna: `--bez-page-all` wymusza `--page 1` i musi dac BLOKADE.
- Drugim analizowanym silnikiem był GenOffice (Apache-2.0), zweryfikowany
  pomiarowo, ale **NIE wpiety w zaden krok workflow**. Workflow stoi w calosci na adeu.
  Nie wolaj go z tego skilla, dopoki nie zapadnie decyzja opisana nizej.

## Atrybucja

Silnik: [adeu](https://github.com/dealfluence/adeu) (c) 2026 Dealfluence Oy, licencja MIT.

Wzorce memo negocjacyjnego (pola tier/rationale/walkaway/precedent, grupowanie
wg tierow) i skanera placeholderow: [evolsb/legal-redline-tools](https://github.com/evolsb/legal-redline-tools)
(MIT). PATTERN, nie kod - oba skrypty napisane od zera pod polskie realia
(wzorce PL: `DO UZUPELNIENIA`, `NN/RR`, `dnia __`, kwoty w zl) i pod format
edits.json adeu zamiast ich wlasnego formatu redlines.

Silnik rozważany, ale niewłączony: [GenOffice `packages/docx-engine`](https://github.com/genspark-ai/genoffice/tree/8f52328/packages/docx-engine), Apache-2.0. Nie jest dystrybuowany z tą wtyczką.

Szczegoly i snapshoty licencji: [THIRD_PARTY_INSPIRATIONS.md](../THIRD_PARTY_INSPIRATIONS.md).

## Drugi silnik - dlaczego lezy nieaktywny

Silnik round-tripu po bajtach z GenOffice (Apache-2.0) oceniono w teście z 2026-08-05. **Nie zastepuje adeu** i nie wolno
go wolac z tego workflow.

Pomiar sledzonych zmian (2026-08-05 wieczor, 71 pism) rozstrzygnal, ze pole
`SaveBlock.revision` NIE produkuje Word Track Changes: `w:ins`/`w:del` laduja na
poziomie `w:body`, tekst usuniety zostaje w `w:t` zamiast `w:delText`, a niezalezny
czytnik (`adeu extract`) nie widzi zmiany w zadnym z 71 plikow. Druga sciezka silnika
(`Run.ins`/`Run.del`) jest poprawna, ale nie daje przewagi nad adeu. Osobno zmierzono
`patchTableCellTexts` - odbudowuje komorke zamiast ja patchowac, wiec do edycji tabel
takze sie nie nadaje bez wlasnej warstwy ochronnej.

Komplet liczb i rekomendacja: [THIRD_PARTY_INSPIRATIONS.md](../THIRD_PARTY_INSPIRATIONS.md)
(sekcja o genoffice) oraz [README GenOffice](https://github.com/genspark-ai/genoffice/tree/8f52328/packages/docx-engine).
Nie włączaj go bez odrębnej decyzji i testu.

