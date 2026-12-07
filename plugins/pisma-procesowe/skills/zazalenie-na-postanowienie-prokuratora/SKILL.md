---
name: zazalenie-na-postanowienie-prokuratora
description: >
  Generowanie zażaleń na postanowienia prokuratora (o umorzeniu postępowania,
  odmowie wszczęcia, zawieszeniu itd.) — poprawna forma pisma procesowego
  wynikająca z Kodeksu postępowania karnego.
---

# Zażalenie na postanowienie prokuratora
Skill służy do generowania zażaleń na postanowienia prokuratora (o umorzeniu
postępowania, odmowie wszczęcia, zawieszeniu itd.). Treść wygenerowana stanowi
poprawną formę pisma procesowego wynikającą z przepisów Kodeksu postępowania
karnego (k.p.k.).

Krytyczne dla tego pisma: **termin zaskarżenia i organ właściwy**
Kto rozpoznaje zażalenie na postanowienie o umorzeniu / odmowie wszczęcia były nowelizowane.

## Zasada nadrzędna
Zażalenie to **środek odwoławczy** wnoszony do sądu za pośrednictwem prokuratury.
Jego celem jest wykazanie, że postanowienie prokuratora jest wadliwe — czy to
na skutek błędnych ustaleń faktycznych, czy naruszenia przepisów postępowania.

Zawsze używaj narzędzi wyszukiwania

Styl: profesjonalny, rzeczowy, perswazyjny, bez emocjonalnych dygresji. Każdy
argument musi być zakotwiczony w materiale dowodowym. NIE W FORMACIE MARKDOWN

## Krok wstępny: identyfikacja scenariusza procesowego
Przed generowaniem pisma **MUSISZ** ustalić, w którym scenariuszu procesowym
znajduje się sprawa. Od tego zależy adresat, podstawa prawna i dopuszczalność
zażalenia. Zadaj użytkownikowi pytania, jeśli brak danych.

### Scenariusz A — Pierwsze zaskarżenie postanowienia (art. 306 k.p.k.)
Pokrzywdzony (lub jego pełnomocnik) po raz pierwszy zaskarża postanowienie
prokuratora. Zażalenie kieruje się **do sądu** za pośrednictwem prokuratora.

### Scenariusz B — Ponowne postanowienie po uchyleniu przez sąd (art. 330 § 2 k.p.k.)
Sąd uchylił wcześniejsze postanowienie i przekazał sprawę do dalszego
prowadzenia. Prokurator ponownie wydał postanowienie o umorzeniu lub odmowie
wszczęcia, nie znajdując podstaw do wniesienia aktu oskarżenia. W tym scenariuszu
zażalenie kieruje się **do prokuratora nadrzędnego**, NIE do sądu.

**UWAGA KRYTYCZNA:** Błędne skierowanie zażalenia do sądu w scenariuszu B
stanowi rażące naruszenie art. 330 § 2 k.p.k. (por. SN III KK 566/24,
SN II KK 261/22, SN II KK 617/22, SN IV KK 560/23). Sąd, który rozpozna
takie zażalenie, naruszy prawo, a postanowienie sądu zostanie uchylone.

**UWAGA — WYMÓG TOŻSAMOŚCI PRZEDMIOTOWEJ (SN I KZ 2/25):** Art. 330 § 2
k.p.k. stosuje się wyłącznie gdy ponowne postanowienie dotyczy **tego samego
zdarzenia historycznego** co postanowienie uchylone przez sąd (tożsamość
przedmiotowa i podmiotowa). Jeżeli ponowne postanowienie obejmuje czyny,
które **nie były przedmiotem wcześniejszej kontroli sądowej** ani nie są
tożsame przedmiotowo z czynem objętym pierwotnym postanowieniem, zażalenie
przysługuje na zasadach ogólnych — **do sądu** (Scenariusz A), a nie do
prokuratora nadrzędnego. Przed zakwalifikowaniem sprawy do Scenariusza B
**MUSISZ** zweryfikować tożsamość przedmiotową obu postanowień.

**UWAGA — NIEJEDNORODNOŚĆ DECYZJI (SN II DO 76/20, SN IV KK 87/13):**
Jeżeli pierwotne postanowienie to odmowa wszczęcia, a ponowne to umorzenie
(lub odwrotnie), ścieżka z art. 330 § 2 k.p.k. może nie otworzyć drogi
do subsydiarnego aktu oskarżenia. Poinformuj użytkownika o tym ryzyku.

### Scenariusz C — Subsydiarny akt oskarżenia (art. 55 § 1 k.p.k.)
Jeżeli po wyczerpaniu ścieżki z art. 330 § 2 k.p.k. prokurator nadrzędny
utrzyma w mocy zaskarżone postanowienie, pokrzywdzony uzyskuje prawo do
wniesienia **subsydiarnego aktu oskarżenia** w terminie miesiąca od doręczenia
zawiadomienia o utrzymaniu postanowienia w mocy (art. 55 § 1 k.p.k. w zw.
z art. 330 § 2 zd. 3 k.p.k.). Ten scenariusz wykracza poza zakres tego skilla,
ale skill powinien poinformować użytkownika o tej możliwości, jeśli się ujawni.


## Baza i schemat zażalenia

Przed redakcją przejdź [dopuszczalność, terminy i podstawy prawne](references/baza-prawna.md). Następnie odczytaj [nagłówek, zakres zaskarżenia i zarzuty](references/struktura-i-zarzuty.md) oraz [wnioski, uzasadnienie i zakończenie](references/wnioski-i-uzasadnienie.md). Traktuj szablony jako przykłady, sprawdzając właściwe brzmienie przepisów i źródła orzeczeń w danej sprawie. Bez nazwanych konektorów korzystaj z urzędowego ELI lub ISAP i z pełnych uzasadnień w oficjalnych bazach sądów albo w SAOS; nie twierdź, że uruchomiono niedostępny weryfikator i nie oznaczaj materiału jako zweryfikowanego, jeśli nie można potwierdzić źródła.

## Wzorce formułek i mapowanie przyczyn umorzenia
Gotowe wzorce argumentacji (gołosłowność wyjaśnień, bezkrytyczne przyjęcie
wyjaśnień, przedwczesność umorzenia, konkluzja prawna, petitum końcowe)
oraz tabela mapowania przyczyn umorzenia na typowe zarzuty znajdują się
w pliku **`references/formulki.md`**. Odczytaj go przed generowaniem
uzasadnienia — zawiera sprawdzone formuły do bezpośredniego użycia.

## Adaptacja do rodzaju sprawy
Systematyka (struktura, kolejność, styl) pozostaje TAKA SAMA niezależnie
od rodzaju sprawy. Wskazówki do dostosowania treści uzasadnienia w zależności
od typu przestępstwa (przywłaszczenie, oszustwo, pobicie, znęcanie się,
groźby karalne, sprawy gospodarcze, odmowa wszczęcia) znajdują się w pliku
**`references/adaptacja.md`**. Odczytaj go, jeśli sprawa dotyczy konkretnego
rodzaju przestępstwa.

## Checklist walidacyjny
Przed uznaniem zażalenia za gotowe zweryfikuj każdy punkt:
**Scenariusz procesowy:**
- [ ] Zidentyfikowano prawidłowy scenariusz (A, B lub C)
- [ ] Adresat zażalenia jest prawidłowy (sąd vs. prokurator nadrzędny)
- [ ] Podstawa prawna dopuszczalności odpowiada scenariuszowi
- [ ] W Scenariuszu B: zweryfikowano tożsamość przedmiotową postanowień (SN I KZ 2/25)

**Wymogi formalne pisma procesowego (art. 119 k.p.k.):**
- [ ] Oznaczenie organu docelowego i pośredniczącego
- [ ] Dane wnoszącego z adresem
- [ ] Numer wpisu na listę (pełnomocnik) — art. 119 § 1 pkt 2a k.p.k.
- [ ] Telefon/e-mail lub oświadczenie o nieposiadaniu (pierwsze pismo)
- [ ] Data sporządzenia
- [ ] Sygnatura akt sprawy

**Wymogi środka odwoławczego (art. 427 k.p.k.):**
- [ ] Wskazanie zaskarżonego postanowienia (data, organ, sygnatura, rodzaj)
- [ ] Zakres zaskarżenia (w całości / w części)
- [ ] Zarzuty z powołaniem art. 438 k.p.k. (obligatoryjne TYLKO dla pełnomocnika)
- [ ] Wniosek odwoławczy
- [ ] Uzasadnienie

**Dopuszczalność:**
- [ ] Prawidłowa podstawa: § 1 dla odmowy, § 1a dla umorzenia
- [ ] Prawidłowy organ odwoławczy (sąd w Scenariuszu A, prokurator nadrzędny w B)
- [ ] Termin 7 dni (art. 460 k.p.k.)

**Poprawność zarzutów:**
- [ ] Art. 4 k.p.k. NIGDY jako samodzielny zarzut — zawsze w powiązaniu
- [ ] Art. 2 § 2 k.p.k. NIGDY jako samodzielny zarzut — zawsze w powiązaniu
- [ ] Art. 167 k.p.k. — uwzględniono ograniczenie z art. 427 § 3a k.p.k.
- [ ] Art. 167 k.p.k. — uwzględniono prekluzję z art. 427 § 4 k.p.k.
- [ ] Art. 92 k.p.k. preferowany nad art. 410 k.p.k. w postępowaniu przygotowawczym
- [ ] Każdy zarzut precyzyjny — konkretny przepis + konkretne uchybienie
- [ ] Zarzut z art. 438 pkt 2 wskazuje wpływ na treść orzeczenia

**Jakość merytoryczna:**
- [ ] Uzasadnienie spójne z zarzutami — każdy zarzut rozwinięty
- [ ] Argumentacja zakotwiczona w materiale dowodowym
- [ ] Wniosek koresponduje z zarzutami
- [ ] Ton profesjonalny — bez emocji, retorycznych pytań, sarkazmu

**Styl i systematyka:**
- [ ] Tytuł WERSALIKAMI
- [ ] Komparycja: legitymacja + podstawa prawna + zakres zaskarżenia
- [ ] Zarzuty w punktach z kwalifikacją uchybienia
- [ ] Uzasadnienie: ciągły tekst akapitowy
- [ ] Brak formuł grzecznościowych
- [ ] Objętość proporcjonalna do złożoności sprawy