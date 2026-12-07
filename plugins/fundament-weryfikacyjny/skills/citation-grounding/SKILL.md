---
name: citation-grounding
description: >
  Mechaniczny weryfikator cytatu dla tekstów prawnych po polsku z GRADIENTEM
  weryfikacji (ISTNIENIE / TREŚĆ / FRAGMENT) - sprawdza string-matchem, czy każdy
  cytat z orzeczenia, ustawy, umowy lub pisma faktycznie istnieje w dokumencie
  źródłowym, czy sygnatura jest realna i czy parafraza oddaje stanowisko sądu,
  zamiast wierzyć modelowi "na oko". Przeciwdziała halucynacjom modelu (w tym
  problemowi "prawdziwy-cytat-fałszywa-teza"), RODO-safe (działa lokalnie), spina
  się z saos-orzecznictwo i eu-sparql-search. Używaj gdy:
  weryfikacja cytatów w opinii prawnej / memo / piśmie procesowym, sprawdzenie czy
  AI nie zmyśliło fragmentu wyroku, przepisu lub sygnatury, czy parafraza nie
  przekręca holdingu, kontrola cytatu przed wysłaniem deliverable do klienta,
  audyt grounding outputu LLM, "sprawdź czy ten cytat jest prawdziwy", "zweryfikuj
  cytaty", "czy ten fragment wyroku istnieje", "grounding", "anti-halucynacja",
  "citation check", "czy AI to zmyśliło", "czy SN to naprawdę orzekł".
attribution:
  - source: jeannesulzer/international-criminal-tribunals-skills
    license: CC-BY-4.0
    relationship: adaptation
    note: >
      Gradient weryfikacji ISTNIENIE/TREŚĆ/FRAGMENT (v2) to adaptacja trójstopniowego
      Existence/Content/Paragraph.
  - source: john-walkoe/courtlistener_citations_mcp
    license: MIT
    relationship: pattern-only
    note: >
      Guard STRONY oparty na niezgodności nazw metodą Jaccarda (v2.1). Stop-listy własne.
metadata:
  author: CONCEPT
  version: 0.9.0
  companion_skills: saos-orzecznictwo, eu-sparql-search, audit-bundle, legal-adversarial, deliverable-fidelity, request-router
---

# Citation Grounding PL - mechaniczny weryfikator cytatu (gradient)

## Filozofia

**Cytat niezweryfikowany mechanicznie = cytat zmyślony, dopóki nie udowodnisz inaczej.**

Model językowy potrafi wygenerować fragment wyroku, który brzmi idealnie - sygnatura,
ton, słownictwo sądu - a którego w orzeczeniu nigdy nie było. Dla opinii prawnej cytującej
nieistniejący fragment SN to katastrofa zawodowa i ryzyko odpowiedzialności (art. 6 Prawa
o adwokaturze, należyta staranność).

**Zasada:** weryfikacja jest **mechaniczna**, nie semantyczna. Nie pytamy modelu „czy ten
cytat pasuje". Robimy string-match znormalizowanego cytatu wobec znormalizowanego źródła.
Match albo go nie ma. Odwrotny ciężar dowodu - to cytat musi się znaleźć w źródle.

## Co nowego w v2 - gradient weryfikacji

v1 sprawdzał tylko jedną rzecz: czy **dosłowny cytat** istnieje w źródle. To zostawiało dwie
ślepe plamy, które v2 zamyka:

1. **Zmyślona sygnatura.** v1 mówił „BRAK ŹRÓDŁA" = luka do uzupełnienia. v2 traktuje
   nierozwiązaną lub rozbieżną kotwicę jako **sygnał możliwego fałszerstwa**. **v2.1 dokłada guard
   STRONY:** sygnatura może być realna, ale doczepiona do INNEJ sprawy - gdy nazwy stron zadeklarowane
   rozjeżdżają się ze stronami rozwiązanego źródła (Jaccard tokenów nośnych < 0.30), to 🔴 blokada
   („prawdziwy cytat, fałszywa teza" już na poziomie kotwicy, nie dopiero w treści).
2. **Prawdziwy cytat, fałszywa teza** (problem Stanford „false-under-true"). Cytat może być
   dosłownie obecny (FRAGMENT zielony), a otaczające twierdzenie - „SN uznał, że…" - przekręca
   to, co sąd faktycznie orzekł. v1 **wprost zwalniał parafrazy** z weryfikacji. To była
   największa luka. v2 wciąga parafrazy w zakres na poziomie TREŚĆ.

**Trzy poziomy** (adaptacja Existence/Content/Paragraph z biblioteki Jeanne Sulzer, CC BY 4.0):

| Poziom | Co potwierdza | Stosuj do |
|---|---|---|
| **ISTNIENIE** | Kotwica - sygnatura/CELEX, data, organ - jest realna i zgadza się z deklaracją | „wyrok z 12.03.2019, II CSK…", „por. II CSK 123/19" |
| **TREŚĆ** | Źródło CO DO ISTOTY zawiera to, co twierdzi output | „SN przyjął, że…", parafraza holdingu |
| **FRAGMENT** | Cytowany akapit/zdanie istnieje dosłownie w źródle | każdy cytat w cudzysłowie, każdy pinpoint akapitu |

**Reguła kalibracji (rdzeń v2):** dopasuj siłę twierdzenia do **osiągniętego** poziomu. Jeśli
output twierdzi na poziomie FRAGMENT (dosłowny cytat), a weryfikacja dochodzi tylko do TREŚĆ
(źródło dotyczy tematu, ale cytatu dosłownie nie ma) → status **KALIBRACJA**: złagodź do
parafrazy ALBO oznacz pinpoint jako prowizoryczny. Pełna doktryna i macierz typów twierdzeń:
`references/gradient-weryfikacji.md`.

## Kontrakt generacyjny - znakuj przy pisaniu, nie tylko weryfikuj po

Grounding post-hoc łapie halucynację na końcu. Taniej jest nie wyprodukować jej wcale.
Gdy **generujesz** tekst prawny (a nie tylko weryfikujesz cudzy), obowiązują trzy klasy
z tagiem **przy linii, której dotyczy** - nie zbiorczo na końcu akapitu:

| Klasa | Kiedy | Jak znakować |
|---|---|---|
| **Zweryfikowane** | Źródło sprawdzone w tej sesji (SAOS/EUR-Lex/ISAP/dokument lokalny) | pełna kotwica przy tezie: `(wyrok SN II CSK NN/RR, SAOS)` |
| **Do sprawdzenia** | Prawdopodobne, ale z pamięci modelu: przepis, termin, wyliczenie | tag przy linii: `[z pamięci - sprawdź w SAOS/ISAP]`, `[wyliczenie modelu - sprawdź]` |
| **Nie używać** | Sygnatura/numer/cytat, którego nie da się rozwiązać | **fail-closed: nie produkuj wcale.** Napisz „zgodnie z utrwalonym orzecznictwem SN [uzupełnij sygnaturę]" zamiast zmyślać numer |

Reguły domknięcia pętli generacja→weryfikacja:

- Klasa **Zweryfikowane** ma pokrycie 1:1 w rekordach zadania dla skryptu - każda taka
  kotwica trafia do `items[]` i musi wyjść 🟢/🟡. Zweryfikowane, które nie przechodzi
  skryptu, to błąd klasyfikacji, nie pech.
- Klasa **Do sprawdzenia** nigdy nie jest cytatem w cudzysłowie ani pinpointem - najwyżej
  parafrazą z tagiem. Cudzysłów zobowiązuje do poziomu FRAGMENT.
- W szablonach i przykładach używaj **jawnych placeholderów** (`II CSK NN/RR`,
  `sygn. akt [uzupełnij]`) - realistyczne sygnatury z przykładów wyciekają do prawdziwych
  outputów (audyt niemieckiego zbioru skilli prawnych: ~58% z 3228 sygnatur w outputach
  było błędnych, w dużej części przeniesionych z materiałów przykładowych).

## Kiedy odpalać

**Zawsze przed wysłaniem do klienta / sądu:**
- Opinia prawna lub memo cytujące orzecznictwo, ustawy, umowę
- Pismo procesowe powołujące fragmenty wyroków
- Każdy output LLM zawierający cytaty, parafrazy holdingów lub powołania sygnatur

**Co teraz JEST w zakresie (zmiana wobec v1):** parafrazy i powołania samej sygnatury -
oznacz je `claim_type` i poddaj weryfikacji na właściwym poziomie. Bez cudzysłowu ≠ bez kontroli.

## Workflow

1. **Zbierz źródła i rozwiąż kotwice** - tekst dokumentu źródłowego dostępny lokalnie:
   - Orzeczenia: `saos-orzecznictwo` (zwraca też datę i organ → kotwica)
   - Akty EU: `eu-sparql-search` (CELEX → kotwica)
   - Ustawy PL / umowy / pisma: dostarcza użytkownik (.txt/.md/.docx → markitdown)
   - Gdy bezpośredni fetch zawiedzie, pracuj **drabinkę źródeł**: `references/drabinka-zrodel.md`
   - **Bez źródła nie ma weryfikacji TREŚĆ/FRAGMENT** - status `BRAK ŹRÓDŁA`, nie „prawdopodobnie ok".

2. **Sklasyfikuj każde twierdzenie** - dla każdego powołania ustal `claim_type` (patrz macierz
   w `references/gradient-weryfikacji.md`). To ustawia WYMAGANY poziom weryfikacji:
   - `cytat_doslowny`, `teza_pinpoint` → FRAGMENT
   - `stanowisko_sadu`, `parafraza` → TREŚĆ
   - `fakt_proceduralny`, `powolanie` → ISTNIENIE

3. **Zbuduj zadanie** - jeden rekord na twierdzenie (format niżej): `quote` dla FRAGMENT,
   `claim_text` dla TREŚĆ, `anchor` + `anchor_resolved` dla ISTNIENIA.

4. **Weryfikacja mechaniczna** - uruchom skrypt:
   ```bash
   node scripts/ground-citations.mjs <plik-zadania.json>
   ```
   Skrypt liczy osiągnięty poziom, porównuje z wymaganym, kalibruje. Exit 1 = twarda blokada.

5. **Klasyfikuj wynik** (skrypt robi to automatycznie):
   - 🟢 `ZWERYFIKOWANY` - osiągnięty poziom ≥ wymagany. Dla FRAGMENT podaje `zakres` {start, end}
     w oryginalnym `source_text` (indeksy JS, koniec wyłączny), `offset` = `zakres.start`,
     `segmenty` dla cytatu z luką i `fragment_zrodla` - dosłowny wycinek źródła do wglądu.
     Przy cytacie z luką zawsze dochodzi pole `opuszczone` z wyciętym tekstem - pokaż je człowiekowi
   - 🟡 `ZMODYFIKOWANY` - tylko dla `powod_kod: diakrytyki` i `powod_kod: znaki` (tabela kodów
     niżej). Zmiana słowa nigdy tu nie trafia
   - 🟡 `WYMAGA_OSADU` - poziom TREŚĆ: terminy nośne obecne, substancję potwierdza człowiek / paraphrase-judge
   - 🟠 `KALIBRACJA` - osiągnięto niżej niż twierdzono (cytat dosłowny nieobecny, temat pokryty) - złagodź tezę
   - 🔴 `NIEZWERYFIKOWANY` - brak trafienia / rozbieżna kotwica = potencjalna halucynacja, BLOKUJ.
     Przy cytacie pole `powod_kod` mówi, co poszło nie tak - tabela kodów jest w sekcji
     „Porównanie na słowach"
   - ⛔ `BRAK ŹRÓDŁA` - nie dostarczono dokumentu / nierozwiązana sygnatura tam, gdzie wymagana

6. **Raport** - zwróć tabelę (niżej). 🔴 i ⛔ = **twarda blokada** (exit 1). 🟠 i 🟡 = **decyzja
   człowieka** przed publikacją (miękka). Nigdy nie przepuszczaj 🔴 milcząco.

Przed tym etapem otwórz [kontrakt wejścia, normalizację i porównanie słów](references/kontrakt-wejscia-i-normalizacja.md) i zastosuj zawarte tam reguły.

## Raport (dla użytkownika)

```
## Raport grounding (gradient) - <nazwa deliverable>

| ID | Źródło        | Typ              | Wym.→Osiąg.        | Status            | Uwaga                                   |
|----|---------------|------------------|--------------------|-------------------|-----------------------------------------|
| C1 | II CSK 123/19 | cytat_doslowny   | FRAGMENT→FRAGMENT  | 🟢 ZWERYFIKOWANY  | znak 4821                               |
| C2 | I CSK 50/18   | stanowisko_sadu  | TREŚĆ→TREŚĆ        | 🟡 WYMAGA_OSADU   | terminy 86% - potwierdź substancję      |
| C3 | III CZP 5/21  | cytat_doslowny   | FRAGMENT→ISTNIENIE | 🔴 NIEZWERYFIKOWANY| brak w źródle - BLOKADA                 |
| C4 | I CSK 50/18   | cytat_doslowny   | FRAGMENT→TREŚĆ     | 🟠 KALIBRACJA     | złagodź do parafrazy lub oznacz prowizor.|
| C5 | II CSK 999/19 | fakt_proceduralny| ISTNIENIE→BRAK     | 🔴 NIEZWERYFIKOWANY| rozbieżna sygnatura - możliwe falszerstwo|
| C6 | I CSK 50/18   | cytat_doslowny   | FRAGMENT→BRAK      | 🔴 NIEZWERYFIKOWANY| zmieniona treść: „15" zamiast „14"       |
| C7 | II CSK 123/19 | cytat_doslowny   | FRAGMENT→BRAK      | 🔴 NIEZWERYFIKOWANY| luka wycina: „nie może"                  |
| C8 | III CZP 5/21  | cytat_doslowny   | FRAGMENT→FRAGMENT  | 🟢 ZWERYFIKOWANY  | luka pomija: „w szczególności"           |

Wynik: 2/8 zweryfikowane. 4 blokady (C3, C5, C6, C7), 1 kalibracja (C4), 1 do osądu (C2).
NIE publikuj dopóki C3, C5, C6 i C7 nie zostaną poprawione lub usunięte. C4 wymaga złagodzenia tezy.
Przy C8 sprawdź, czy pominięte słowa nie zmieniają sensu.
```

## Integracja z innymi skillami

- **`request-router`** routuje TU, gdy zapytanie zawiera powołania. Wysoka stawka →
  rozwiąż wszystkie kotwice (ISTNIENIE) + paraphrase-judge na 🟡.
- **`saos-orzecznictwo` / `eu-sparql-search`** = resolver kotwic (dają `anchor_resolved`) i źródło tekstu.
- **`deliverable-fidelity`** pyta „czy nic nie wypadło z podsumowania"; ten skill pyta „czy to,
  co zostało, jest prawdziwe". Komplementarne - oba przed wysłaniem high-stakes.
- 🟡 `WYMAGA_OSADU` to dokładnie wejście dla warstwy paraphrase-judge (kaskada PATRON) -
  mechanika robi tani pre-filtr, osąd substancji robi człowiek lub model.
