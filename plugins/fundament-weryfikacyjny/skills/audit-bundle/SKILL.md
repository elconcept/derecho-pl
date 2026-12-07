---
name: audit-bundle
description: >
  Pakuje output w jeden ustrukturyzowany folder z manifestem i hashami integralności SHA256.
  Dowód należytej staranności i record-keepingu. Używaj po zakończeniu redakcji pisma aby zarchiwizować dowód.
---

# Audit Bundle - artefakt zgodności dla outputu AI prawnego

## Filozofia
**Jeśli nie potrafisz odtworzyć, jak AI doszło do wyniku, nie powinieneś wysyłać tego wyniku.**

AI Act art. 12 wymaga rejestrowania zdarzeń (prowadzenia rejestrów) dla systemów wysokiego ryzyka,
art. 14 - nadzoru człowieka, art. 50 - poinformowania osoby, że treść została wygenerowana przez AI.
Dla kancelarii używającej AI w pracy
z klientem oznacza to: dla każdego istotnego deliverable musi istnieć ślad - jaki model, jakie
źródła, jaka weryfikacja, jaki koszt, kto zatwierdził. Ten skill składa ten ślad w jedną paczkę
z hashami integralności, tak by dało się ją odtworzyć i wykazać przy audycie.

To nie jest deliverable dla klienta. To deliverable dla audytora, regulatora i Twojej własnej
odpowiedzialności zawodowej.

## Co wchodzi do paczki
| Artefakt | Źródło | Wymagane |
|---|---|---|
| Deliverable finalny | praca prawna | TAK |
| Ślad rozumowania | transcript `adversarial-legal-review-pl` lub log analizy | TAK dla high-stakes |
| Raport grounding | output `citation-grounding-pl` | TAK jeśli były cytaty |
| Log kosztu | tokeny / koszt przebiegów | TAK |
| Metadane | model, wersja, data, źródła, autor, zatwierdzający | TAK |
| Pseudonimizacja | mapa `let-it-be` (jeśli użyta) - TRZYMANA OSOBNO, nie w paczce | warunkowo |

## Workflow

Skrypt wymaga dostępu do plików i wykonania kodu. Użyj wyłącznie przekazanych i zatwierdzonych do paczki plików. Bez tej możliwości zwróć listę artefaktów i braków; nie deklaruj utworzenia plików ani wyliczenia sum.
1. **Zbierz artefakty** - upewnij się, że istnieją pliki: deliverable, transcript/ślad,
   raport grounding, log kosztu. Brakujące oznacz w manifeście jako `MISSING` - paczka i tak
   powstaje, ale z widoczną luką (audytor musi widzieć, czego nie ma).

2. **Opisz manifest** - przygotuj descriptor JSON (patrz FORMAT) z metadanymi i ścieżkami do
   artefaktów.

3. **Złóż paczkę** - uruchom skrypt:
   ```bash
   node scripts/assemble-bundle.mjs <descriptor.json> <katalog-docelowy>
   ```
   Skrypt: kopiuje artefakty do ustrukturyzowanego folderu, liczy SHA256 każdego pliku
   (integralność), generuje `manifest.json` + czytelny `INDEX.md`.

4. **Zweryfikuj kompletność** - skrypt zwraca listę `MISSING` i ostrzega, jeśli brak
   record-keepingu wymaganego dla high-stakes. Uzupełnij albo świadomie odnotuj brak.

5. **Archiwizuj** - paczka idzie do rejestru AI kancelarii. Mapa pseudonimizacji NIGDY nie ląduje
   w paczce - trzymana osobno, dostęp ograniczony (to klucz do re-identyfikacji = dane osobowe).

## Format descriptora (input skryptu)
```json
{
  "deliverable_id": "OPINIA-2026-018",
  "tytul": "Opinia w sprawie ważności klauzuli X",
  "data": "2026-05-22",
  "model": "claude-opus-4-7",
  "autor": "Wiesław Mazur",
  "zatwierdzajacy": "adw. ...",
  "stawka": "WYSOKA",
  "zrodla": ["II CSK NN/RR", "art. 385(1) KC", "CELEX 32024R1689"],
  "pseudonimizacja_uzyta": true,
  "artefakty": {
    "deliverable": "sciezka/do/opinia-final.md",
    "slad_rozumowania": "sciezka/do/adversarial-transcript.md",
    "raport_grounding": "sciezka/do/grounding-report.json",
    "log_kosztu": "sciezka/do/cost.json"
  }
}
```

Pole `zrodla` to lista dowolnych identyfikatorów źródeł w formie tekstowej (sygnatura, oznaczenie
przepisu, numer CELEX, nazwa pliku) - skrypt zapisuje je bez parsowania, służą tylko do opisu paczki.

## Struktura wygenerowanej paczki
```
OPINIA-2026-018/
├── INDEX.md              # czytelne streszczenie: co, kiedy, model, źródła, kompletność
├── manifest.json         # metadane + SHA256 każdego artefaktu + status MISSING
├── 01-deliverable/
├── 02-slad-rozumowania/
├── 03-grounding/
└── 04-koszt/
```

## Output (raport po złożeniu)
```
## Paczka audytowa: OPINIA-2026-018

Zlokalizowana: <katalog>/OPINIA-2026-018/
Artefakty: 4/4 obecne | 0 MISSING
Integralność: 4 pliki zahashowane (SHA256 w manifest.json)
High-stakes: TAK → wymóg śladu rozumowania SPEŁNIONY ✅
Pseudonimizacja: użyta → mapa NIE w paczce (trzymaj osobno) ⚠️

Gotowe do archiwizacji w rejestrze AI kancelarii.
```

## Ochrona danych (RODO)
- Skill działa lokalnie - kopiowanie plików i hashowanie w Node, bez sieci.
- **Mapa pseudonimizacji nigdy nie wchodzi do paczki** - to klucz re-identyfikacji (dane osobowe
  art. 4 pkt 5 RODO). Paczka audytowa ma być bezpieczna do pokazania audytorowi; mapa - nie.
- Jeśli deliverable zawiera dane wrażliwe, rozważ przechowywanie w paczce hasha + lokalizacji
  zamiast pełnej treści (decyzja kancelarii / inspektora ochrony danych).

## Integracja z AI Act i resztą stacku
- **art. 12** prowadzenie rejestrów: manifest + hashe = odtwarzalny rejestr zdarzeń.
- **art. 50** poinformowanie o AI: INDEX.md mówi jasno, że wynik powstał z udziałem AI i jakiego modelu.
- **art. 14** nadzór: pole `zatwierdzajacy` = człowiek wziął odpowiedzialność.
- Wejścia produkują: `adversarial-legal-review-pl` (ślad), `citation-grounding-pl` (raport).
- Pokrewny: `matematic-video-governance` robi to samo dla wideo; ten skill - dla pism prawnych.

[Plan przyszłych rozszerzeń](references/roadmap.md) jest materiałem opcjonalnym; otwórz go tylko na wyraźne zlecenie rozwinięcia narzędzia.

## Wspólne reguły wtyczki fundament-weryfikacyjny (Fundament weryfikacyjny)

Te reguły obowiązują w każdym skillu tej wtyczki, także gdy sam skill milczy. Są skopiowane do każdego skilla, więc działają zarówno po instalacji całej wtyczki, jak i pojedynczego skilla. Pełniejszy standard: https://github.com/matematicsolutions/awesome-matematic-skills-pl/tree/main/references

### Pięć warstw ochrony (przed każdym disclaimerem)
1. **Weryfikacja źródła** - przepisy i orzecznictwo z baz, nie z pamięci modelu.
2. **Klasa pewności** - każda teza prawna oznaczona: zweryfikowane / do sprawdzenia / nie używać.
3. **Kontrola przesłanek** - fakty od użytkownika sprawdza się przed analizą.
4. **Jawny zakres ujemny** - każdy skill mówi, czego NIE robi.
5. **Bramka człowieka** - uprawniona osoba sprawdza i zatwierdza wynik.

Jeśli błąd przeszedłby bez zatrzymania przez warstwy 1-5, wina jest w skillu. Naprawiamy narzędzie, nie dopisujemy noty. Nota "to nie porada prawna" nie zatrzymuje błędu i nie przenosi odpowiedzialności.

### Tagi pewności

- **Zweryfikowane** - źródło sprawdzone w sesji, z pełną sygnaturą: `(kodeks cywilny art. 415)`, `(wyrok SN II CSK NN/RR, SAOS)`.
- **Do sprawdzenia** - prawdopodobne, niezweryfikowane: `[sprawdź w SAOS]`.
- **Nie używać** - zmyślona sygnatura lub przepis. Pomiń, nigdy nie wymyślaj numeru.

Tag stoi przy linii, której dotyczy. Samo istnienie sygnatury nie wystarcza - treść trzeba sprawdzić.

### Bramka człowieka

Nic nie zostaje wysłane, złożone, podpisane ani opublikowane, zanim sprawdzi i zatwierdzi to uprawniony człowiek. Wynik skilla to projekt, nie gotowy dokument.

### Zakres pluginu

Fundament weryfikacyjny jest neutralny jurysdykcyjnie - to rdzeń metody, nie substancja prawa. Nie łączy się z żadnym źródłem zewnętrznym (brak konektorów MCP) i nie wysyła danych na zewnątrz. Substancję dostarczają osobne pluginy (orzecznictwo, dokumenty).
