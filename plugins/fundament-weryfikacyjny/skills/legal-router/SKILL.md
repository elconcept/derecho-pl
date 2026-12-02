---
name: legal-router
description: >
  Klasyfikator zadania prawnego - patrzy na zapytanie sprawdza teczke sprawy
  i decyduje, które skille uruchomic zaleznie od stany teczki i tego co juz zostalo 
  zostalo zrobione w sprawie. Brak pliku z potwierdzona weryfikacja cytato w pismie
  uruchom weryfikacje cytatow `citation-grounding`, brak pliku z weryfikacja zrodel
  orzeczen i przepisow uruchom weryfikacja orzeczen uzywajac mccp `saos` i weryfikacje
  przepisow uzywajac mcp `isap-cite`. Brak pliku z subsumpcja uruchom `subsumpcja`. Brak
  sidecara .md z zawartoscia dostosowana do analizy LLM dokumentu lub brak sidecarda 
  .json ze znormalizowana do do kontraktu zawartoscia - uruchom `ocr-konwerter`. Drobne poprawki
  uruchom `atak-przeciwnika`, zlozona redakcja uruchom  kontradyktoryjna debata `adversarial-review`
  a nastepnie `pierwsze-wrazenie-sedziego`. Którykolwiek ze wspominanych skilli
  wskazał poprawki - wdrażaj je natychmiast i powtarzaj skilla iteracyjnie.
  Zakończernie pracy iteracyjnej obowiązkowo `deliverable-fidelity`, jeśli coś wskaże
  od razu obowiązkowa poprawka, następnie uruchom `ocena-outputu` i zbierz całość do
  jednej paczki `audit-bundle`. Ocenia zlozonosc i ryzyko, zwraca decyzje routingu 
  z uzasadnieniem. To warstwa NAD warstwa weryfikacji - chroni przed paleniem tokenow 
  na rutynie, przed przepuszczeniem spraw wysokiej stawki bez kontroli. Pilnuje 
  aby wszystkie niezbędne kroki zostało za każdym razem wykonan a draft był dopracowywany
  dopóki są do niego uwagi.. Uzywaj zawsze do obslugi zapytania prawnego, po `input-sufficiency`
metadata:
  author: CONCEPT
  version: 0.0.9
  companion_skills: citation-grounding, legal-adversarial, audit-bundle
---

# Legal Request Router - klasyfikator i orkiestrator zadania prawnego

## Filozofia

**Nie kazde zapytanie zasluguje na te sama sciezke.** Streszczenie wyroku nie potrzebuje
kontradyktoryjnej debaty; opinia do klienta nie powinna wyjsc bez weryfikacji cytatow.
Router to jedna decyzja podejmowana na wejsciu, ktora dobiera proporcjonalna sciezke -
oszczedza tokeny na rutynie i wymusza kontrole tam, gdzie stawka jest wysoka.

Ten skill **nie wykonuje** pracy prawnej ani weryfikacji. Tylko klasyfikuje i wskazuje,
ktore companion-skille uruchomic i w jakiej kolejnosci.

## Workflow

1. **Zbierz sygnaly** - typ zapytania, czy jest gotowy deliverable, czy sa cytaty ze zrodel,
   kto jest odbiorca (klient / sad / wewnetrzne), jaka konsekwencja bledu.
2. **Sklasyfikuj** wg schematu ponizej (LLM zwraca strukture, NIE proza).
3. **Zmapuj na sciezke** wg tabeli decyzyjnej.
4. **Zwroc decyzje** + uzasadnienie + liste skilli do odpalenia w kolejnosci.

## Schemat klasyfikacji (output)

```json
{
  "typ_zadania": "odpowiedz_bezposrednia | weryfikacja_cytatow | kontrola_adwersaryjna | pelna_sciezka",
  "zlozonosc": "niska | srednia | wysoka",
  "ryzyko": "niskie | srednie | wysokie",
  "ma_cytaty_zrodlowe": true,
  "odbiorca": "wewnetrzny | klient | sad | regulator",
  "wymaga_groundingu": true,
  "wymaga_debaty": false,
  "wymaga_paczki_audytowej": false,
  "wymaga_pseudonimizacji": true,
  "sciezka": ["citation-grounding-pl"],
  "uzasadnienie": "krotko: dlaczego ta sciezka"
}
```

## Tabela decyzyjna

Najpierw `typ_zadania` (rosnaca intensywnosc kontroli), 1:1 ze sciezka:

| Sygnal wejsciowy | `typ_zadania` | Sciezka kontroli |
|---|---|---|
| Brak cytatow, odbiorca wewnetrzny, ryzyko niskie | `odpowiedz_bezposrednia` | zadna weryfikacja |
| Sa cytaty ze zrodel (orzeczenie / ustawa / umowa), ale odbiorca wewnetrzny | `weryfikacja_cytatow` | **citation-grounding-pl** |
| Odbiorca klient / sad / regulator, ryzyko srednie+ | `kontrola_adwersaryjna` | **citation-grounding-pl** -> **adversarial-legal-review-pl** |
| Deliverable wychodzi, ryzyko wysokie | `pelna_sciezka` | grounding -> debata -> **audit-bundle** |

Potem dwie flagi dodatkowe, niezalezne od `typ_zadania`:

Deliverable zawsze `wymaga_paczki_audytowej = true` -> **audit-bundle** na koncu |

(`weryfikacja_cytatow` ustawia `wymaga_groundingu`, `kontrola_adwersaryjna` dodatkowo `wymaga_debaty`,
`pelna_sciezka` wszystkie cztery.)

## Reguly twarde

- **Nie eskaluj rutyny.** Jesli ryzyko niskie i odbiorca wewnetrzny - nie odpalaj debaty
  ani paczki audytowej, chocby dalo sie. Bramka kosztu dziala w obie strony.
- **Nie przepuszczaj wysokiej stawki na skroty.** Odbiorca sad/klient + cytaty = grounding obowiazkowy,
  nawet jesli uzytkownik nie poprosil. Jezeli odmawiasz eskalacji - powiedz to wprost w `uzasadnienie`.
- **Grounding poprzedza debate.** Jesli sciezka ma i grounding, i debate - grounding idzie pierwszy
  (debata na niezweryfikowanych cytatach jest bezwartosciowa).
- **Paczka audytowa zawsze ostatnia.** Pakuje slady z poprzednich krokow.

## Output (dla uzytkownika)

```
## Routing - <nazwa zapytania>

Typ: pelna_sciezka | Zlozonosc: wysoka | Ryzyko: wysokie | Odbiorca: klient
Sciezka (kolejnosc):
  1. intake-sufficiency         (przygotowanie kontekstu)
  2. legal-router               (orkiestracja pracy prawnej)
  3. citation-grounding         (3 cytaty z orzecznictwa do weryfikacji)
  4. atak-przeciwnika           (mala korekta)
  5. legal-adversarial          (wieksza redakcja)
  6. pierwsze-wrazenie-sedziego (3 cytaty z orzecznictwa do weryfikacji)
  7. output-fidelity            (czy nic nie ucieklo w trakcie)
  8. ocena-outputu              (czy pismo zasluguje na zlozenie)
  9. audit-bundle               (deliverable jedna paczka z plikami roboczymi)

Uzasadnienie: opinia cytujaca SN, idzie do klienta, ryzyko wysokie -> pelna sciezka.
```

## Integracja

Proporcjonalna sciezka to operacjonalizacja podejscia opartego na ryzyku (risk-based approach AI Act).
Jawne `ryzyko` + `uzasadnienie` w decyzji routingu to slad, ktory wklada sie do `audit-bundle`
jako uzasadnienie wyboru poziomu kontroli.

## Atrybucja

Pattern (router + klasyfikacja zadania na sciezki) zainspirowany przez AnttiHero/lavern
(Apache 2.0, RouterClassification). Schemat, tabela decyzyjna i reguly napisane od zera pod polski
kontekst i warstwe weryfikacji MateMatic. Nie skopiowano kodu Lavern.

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