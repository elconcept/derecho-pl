## Format zadania (input skryptu)

> Wszystkie sygnatury, strony i cytaty w przykładach tego pliku są **fikcyjne** - ilustrują
> format, nie realne sprawy. Nie przenoś ich do zadań ani deliverable.

```json
{
  "items": [
    {
      "id": "C1",
      "source_id": "II CSK 123/19",
      "claim_type": "cytat_doslowny",
      "quote": "sąd związany jest granicami zaskarżenia",
      "source_text": "<pełny znormalizowany tekst orzeczenia>"
    },
    {
      "id": "C2",
      "source_id": "I CSK 50/18",
      "claim_type": "stanowisko_sadu",
      "claim_text": "SN przyjął, że klauzula waloryzacyjna w umowie kredytu jest dopuszczalna",
      "source_text": "<pełny tekst orzeczenia>"
    },
    {
      "id": "C3",
      "source_id": "II CSK 123/19",
      "claim_type": "fakt_proceduralny",
      "anchor":          { "sygnatura": "II CSK 123/19", "data": "12.03.2019", "organ": "SN Izba Cywilna", "strony": "Kowalski przeciwko Bank Millennium S.A." },
      "anchor_resolved": { "sygnatura": "II CSK 123/19", "data": "2019-03-12", "organ": "Sąd Najwyższy Izba Cywilna", "strony": "Nowak przeciwko Skarb Państwa" }
    }
  ]
}
```

`anchor` = co twierdzi output. `anchor_resolved` = co zwrócił resolver (SAOS/EUR-Lex). Skrypt
porównuje mechanicznie (rozwija skróty: `SN`→`sąd najwyższy`, `NSA`, `TK`, `TSUE`…, normalizuje
daty `DD.MM.YYYY`↔`YYYY-MM-DD`). Brak `claim_type` → domyślnie `cytat_doslowny` (zachowanie v1).

**Pole `strony`** (opcjonalne, string „X przeciwko Y" albo tablica nazw) uruchamia **guard STRONY**:
gdy sygnatura się zgadza, ale nazwy stron zadeklarowane vs rozwiązane rozjeżdżają się (Jaccard tokenów
nośnych `< 0.30` przy ≥2 tokenach) → 🔴 blokada („prawdziwy cytat, fałszywa teza" na poziomie kotwicy).
Częściowa zgodność (`0.30–0.50`) → 🟡 miękka uwaga. Stop-lista odsiewa formy prawne (`sp. z o.o.`,
`S.A.`, `przeciwko`, `v.`, `i inni`), więc `Bank Millennium S.A.` ≡ `Bank Millennium Spółka Akcyjna`.
`anchor_resolved.strony` dostarcza resolver (SAOS zwraca strony postępowania).

## Reguły normalizacji (co robi skrypt)

Aby uniknąć fałszywych 🔴 z powodu kosmetyki, przed porównaniem skrypt:
- składa wejście do NFC (źródło zapisane w NFD porównuje się jak zapisane w NFC)
- sprowadza do lowercase (`ß`/`ẞ` → `ss`, odpowiednik `casefold` Pythona), zwija białe znaki
- ujednolica **wszystkie** cudzysłowy (`„` `"` `»` `‹` `‚` `'` `´` → `"`) i **całą rodzinę kresek**
  (`‐` `‑` `‒` `–` `—` `―` `−` `⁃` `－` → `-`), rozwija wielokropek `…` → `...`
- usuwa znaki niewidzialne w PDF, a obecne w warstwie tekstowej: miękki dywiz `U+00AD`,
  zerowa szerokość `U+200B`/`U+200C`/`U+200D`, BOM, word joiner
- usuwa myślniki przenoszenia (`praw-\nnik` → `prawnik`), **miękki dywiz na łamaniu też**
  (renderuje się wyłącznie tam, więc tam znaczy przeniesienie)
- traktuje `(...)`, `[...]` i `...` w cytacie jako lukę - sprawdzaną według reguł z sekcji niżej
- przy kotwicy: rozwija skróty organów, normalizuje formaty dat, porównuje sygnatury bez kropek
- przy TREŚCI: wyciąga terminy nośne (≥4 znaki, bez stopwords), liczy pokrycie w źródle (próg 0.7)

Normalizacja NIE zmienia treści merytorycznej - jeśli słowo jest inne, to nadal 🔴.

## Porównanie na słowach (od v3.0)

Po normalizacji skrypt porównuje cytat ze źródłem słowo po słowie. Cudzysłów wokół cytatu i
„14 dni" zamienione na „15 dni" to dla niego dwie różne sprawy: pierwsza nie jest różnicą, druga
blokuje. Reguły:

- **Każde inne słowo to zmieniona treść i blokada.** Nie ma progu „prawie pasuje". Wynik podaje
  parę: słowo z cytatu i słowo ze źródła. Pole `twarda` mówi, czy różnica dotyczy liczby,
  liczebnika, miesiąca, przeczenia albo spójnika.
- **Przecinki, nawiasy i cudzysłowy nie są treścią.** Kropka, średnik, dwukropek, `§`, `%`, liczby
  z przecinkiem (`2,5`) i cyfry w indeksie górnym są porównywane jak słowa.
- **Luka w cytacie jest sprawdzana, nie przepuszczana.** Segmenty muszą stać w źródle po kolei.
  Wycięty tekst zawsze wraca w polu `opuszczone`. Jeśli luka wycina liczbę, spójnik, przeczenie,
  wyjątek, słowo kierunku („przed", „po", „mniej", „więcej") albo słowo z przedrostkiem
  „nie-"/„bez-", wynik to blokada.
- **Odnośnik redakcyjny tekstu jednolitego** przyklejony do słowa (`zdrowia.4)`) nie liczy się
  jako różnica, gdy cytat go pomija. Inny numer odnośnika w cytacie jest różnicą.
- **Wyraz inaczej połamany to ten sam wyraz.** „napra- wienia" i „naprawienia" są zgodne. Przy
  cyfrach podział jest treścią: „1 25 zł" to nie „125 zł". Wyjątek: poprawny zapis tysięcy
  („10 000" i „10000").
- **Wtrącenie cytującego w nawiasie kwadratowym** („jeżeli [spółka] została zawarta") jest pomijane
  przy porównaniu i wraca w polu `wtracenia`. Wtrącenie ze słowem zmieniającym sens („[nie]",
  „[bez]", „[lub ...]") blokuje. `[...]` to luka, a `[1]` przy numerze jednostki to indeks.

Kody powodu (`powod_kod`) i to, co niosą:

| Kod | Status | Co się stało | Co pokazać człowiekowi |
|---|---|---|---|
| `zmieniona_tresc` | 🔴 | co najmniej jedno słowo cytatu jest inne niż w źródle | pary z `roznice`: słowo z cytatu i słowo ze źródła |
| `opuszczenie_istotne` | 🔴 | luka wycina słowo, które może zmienić sens | `opuszczone` i `opuszczone_istotne` |
| `opuszczenie_za_szerokie` | 🔴 | segmenty cytatu stoją w źródle ponad 40 słów od siebie | `fragment_zrodla` |
| `opuszczenie_niesprawdzalne` | 🔴 | segment cytatu z luką ma mniej niż 3 słowa | sam cytat |
| `wtracenie_istotne` | 🔴 | cytat dopisuje w nawiasie kwadratowym słowo zmieniające sens („Sąd [nie] może") | `wtracenia` i `wtracenia_istotne` |
| `krotki_cytat_niezgodny` | 🔴 | cytat krótszy niż 3 słowa z liczbą, przeczeniem albo spójnikiem nie stoi w źródle dosłownie | `fragmenty_zrodla` |
| `diakrytyki` | 🟡 | słowa różnią się wyłącznie znakami diakrytycznymi (ślad OCR) | pary z `roznice` |
| `znaki` | 🟡 | cytat krótszy niż 3 słowa, bez liczby, przeczenia i spójnika, różni się pojedynczymi znakami | `fragmenty_zrodla` |

Zweryfikowany cytat z luką nie ma kodu powodu, ale ma pole `opuszczone` - też je pokaż.

Czego to porównanie nie ocenia: kompletności myśli. Wierny fragment urwany przed wyjątkiem
(„kara wynosi 5 lat" przy źródłowym „..., chyba że sąd orzeknie inaczej") przechodzi, bo
sprawdzane są słowa, które cytujący podał. Lista słów istotnych w luce jest listą form, a nie
analizą składni. Dlatego przy każdej luce pokaż człowiekowi pole `opuszczone`, a nie sam status.

### Reguła normalizacji ma JEDEN DOM (od 2026-08-30)

Tablica prawdy: `contract/normalizacja.cases.json` w skillu `document-contract`
Czytają ją **oba** runtime'y - ten skrypt (Node) i `evidence.py` (Python) po stronie
`document-contract`. Zgodność jest bramkowana w obu zestawach testów; zmiana samej
tablicy zapala oba naraz (sprawdzone mutacją).

Dlaczego to powstało: do 08-30 każda strona miała własną implementację tej samej reguły.
Tutejsza gubiła **sześć z ośmiu** mierzonych znaków, które polski PDF wstawia naprawdę -
`U+2011` w sygnaturach akt, `U+00AD` w justowanych akapitach, `U+2212`, `U+200B`, `U+2026`
oraz wejście w NFD. Skutek był groźniejszy niż przeoczenie: na poziomie **FRAGMENT** skrypt
orzekał „cytatu nie ma w źródle" o cytacie, który tam był - czyli stawiał zarzut halucynacji,
którego przyczyną był błąd normalizacji. Ten sam fakt w dwóch domach rozjeżdża się po cichu.
