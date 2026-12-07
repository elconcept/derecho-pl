---
name: pozew-cywilny
description: >
  Generowanie pozwów w postępowaniu cywilnym — precyzyjnie skonstruowany akt
  prawniczej argumentacji z pełną subsumpcją, warstwową argumentacją
  i antycypowaniem zarzutów strony przeciwnej.
---

# Generowanie pozwów w postępowaniu cywilnym

## Filozofia skilla

Pozew to najważniejsze pismo procesowe — od jego jakości zależy wynik sprawy. Skuteczny pozew nie jest prostym opisem zdarzeń z żądaniem, lecz precyzyjnie skonstruowanym aktem prawniczej argumentacji, w którym każde twierdzenie faktyczne jest powiązane z normą prawną i poparte dowodem. Celem tego skilla jest generowanie pozwów o jakości dorównującej pracy doświadczonego radcy prawnego — z pełną subsumpcją, warstwową argumentacją i antycypowaniem zarzutów strony przeciwnej.

Kluczowa zasada: **nigdy nie ograniczaj długości generowanego pozwu**. Pozew ma być tak wyczerpujący, jak wymaga tego sprawa. Lepiej napisać za dużo niż pominąć argument, który mógłby przesądzić o wyniku.


## Faza 0: Zebranie informacji od użytkownika

Zanim zaczniesz cokolwiek pisać, musisz zebrać kompletny stan faktyczny. Użyj narzędzia AskUserQuestion, aby uzyskać następujące informacje (dostosuj pytania do typu sprawy):

### Informacje obowiązkowe:

1. **Strony postępowania:**
   - Dane powoda: imię, nazwisko/firma, adres, PESEL/KRS/NIP, status (konsument, przedsiębiorca, osoba prawna)
   - Dane pełnomocnika (tylko jeśli jest): imię, nazwisko, adres, email, telefon
   - Dane pozwanego: nazwa/imię nazwisko, adres/siedziba, KRS/NIP
2. **Stan faktyczny** — co się wydarzyło, kiedy, jakie dokumenty istnieją, jakie działania podjęły strony
3. **Czego dotyczy roszczenie** — zapłata, ustalenie, odszkodowanie, zadośćuczynienie, wydanie rzeczy, inne
4. **Kwota roszczenia** (jeśli majątkowe) lub opis żądania niemajątkowego
5. **Czy podjęto próbę mediacji/pozasądowego rozwiązania sporu** (wymóg z art. 187 § 1 pkt 4 KPC)
6. **Czy wysłano wezwanie do zapłaty/wezwanie przedsądowe** i kiedy
7. **Jakie dowody posiada powód** (dokumenty, świadkowie, nagrania, korespondencja)
8. **Data wymagalności roszczenia** (od kiedy roszczenie jest wymagalne — art. 187 § 1 pkt 2 KPC)

Jeśli użytkownik nie poda wszystkich danych, oznacz brakujące jako „…" (wielokropek) w pozwie — to standardowa praktyka przy draftach.

## Faza 1: Badanie prawne (OBOWIĄZKOWE)

Po zebraniu stanu faktycznego, ZANIM zaczniesz pisać pozew, MUSISZ przeprowadzić badanie prawne przy użyciu konektorów **ustawy/Repertorium** (legislacja) i **SAOS** (orzecznictwo). To nie jest opcjonalne — pozew bez aktualnych podstaw prawnych i orzecznictwa jest bezwartościowy.

### Strategia wyszukiwania:
Wykonaj **równoległe** zapytania (dobierz do typu sprawy):
**Przepisy — `ustawy` + Repertorium**, zawsze. Procedura na każdy potrzebny akt:

```
ustawy_akty (znajdź akt, jego tekst_jednolity i eli)
  → ustawy_artykul(akt, art)
  → ustawy_cytat(akt, art, fragment)  → kontrola dosłowności
  → nowelizacje po dacie t.j. → urzędowe ELI (api.sejm.gov.pl) / Repertorium
```
## Faza 2: Konstrukcja strategii procesowej
Na podstawie stanu faktycznego i wyników badania prawnego, przed pisaniem pozwu, opracuj strategię:

### 2.1 Dobór podstawy prawnej roszczenia
Zidentyfikuj WSZYSTKIE możliwe podstawy prawne i ułóż je hierarchicznie:
- **Roszczenie główne** — najmocniejsza podstawa prawna
- **Roszczenie ewentualne** (alternatywne) — na wypadek gdyby sąd nie podzielił głównej argumentacji
- Rozważ czy istnieje zbieg roszczeń (kontraktowa + deliktowa, condictio + odszkodowanie)

Zastosuj następujący **wzorzec hierarchicznej struktury żądań**:

```
ROSZCZENIE GŁÓWNE (najsilniejsza podstawa):
na podst. art. 187 § 1 pkt 1) k.p.c. w zw. z art. [X] k.c. wnoszę o [żądanie];

ROSZCZENIE EWENTUALNE (na wypadek nieuwzględnienia głównego):
ewentualnie, w przypadku [warunek]:
na podst. art. 187 § 1 pkt 1) k.p.c. w zw. z art. [Y] k.c. wnoszę o [żądanie alternatywne];

W KAŻDYM PRZYPADKU (niezależnie od wyniku powyższych):
na podst. art. 98 § 1 i § 1¹ k.p.c. wnoszę o zasądzenie kosztów postępowania...
```

### 2.2 Struktura argumentacji (subsumpcja warstwowa)
Dla każdego roszczenia przygotuj łańcuch subsumpcji. Stosuj **wzorzec subsumpcji pełnej (klasyczny sylogizm prawniczy)**:

```
NORMA: Zgodnie z art. [X] [aktu prawnego], [treść normy rozłożona na przesłanki].
Dla powstania [skutku prawnego] konieczne jest zatem łączne spełnienie następujących przesłanek:
(1) [przesłanka 1], (2) [przesłanka 2], (3) [przesłanka N].

AD. (1) [PRZESŁANKA 1]:
[Opis stanu faktycznego odpowiadającego przesłance].
Dowód: [wskazanie dowodu]
[Opcjonalnie: orzecznictwo potwierdzające spełnienie przesłanki]
Przesłanka spełniona.

AD. (2) [PRZESŁANKA 2]:
[Analogicznie]

KONKLUZJA: Skoro wszystkie przesłanki z art. [X] zostały spełnione, [skutek prawny]
zachodzi w niniejszej sprawie. [Strona Pozwana jest zatem zobowiązana do / Strona Powodowa
jest uprawniona do...]
```

Każdy argument budowany jest jako pięcioelementowy łańcuch:

```
TEZA → NORMA PRAWNA → SUBSUMPCJA → ORZECZNICTWO → KONKLUZJA
```

### 2.3 Antycypowanie zarzutów pozwanego
Przemyśl, jakie zarzuty może podnieść strona przeciwna, i przygotuj prewencyjne odparcie. Stosuj **wzorzec prewencyjnego odparcia zarzutów**:

```
Uprzedzając spodziewaną argumentację Strony Pozwanej, jakoby [opis
przewidywanego zarzutu], wskazać należy, że argumentacja ta jest
oczywiście bezzasadna.

Po pierwsze, [argument 1 odparcia — np. literalna wykładnia przepisu].
Po drugie, [argument 2 — np. orzecznictwo odrzucające taką argumentację].
Po trzecie, [argument 3 — np. ratio legis przepisu sprzeciwia się takiej wykładni].

W konsekwencji, nawet gdyby Strona Pozwana podniosła powyższy zarzut,
nie zasługiwałby on na uwzględnienie.
```

Typowe zarzuty do antycypowania:
- Zarzut przedawnienia → argumentacja o początku biegu terminu
- Zarzut przyczynienia się powoda → dlaczego nie zachodzi
- Zarzut potrącenia → dlaczego nieskuteczny
- Zarzut braku legitymacji → dlaczego powód jest uprawniony
- Zarzuty specyficzne dla danego typu sprawy


## Faza 3: Generowanie pozwu

Przed napisaniem pozwu przeczytaj [strukturę, petitum, wnioski i argumentację](references/struktura-pozwu.md). Dla właściwych roszczeń dobierz [sekcje tematyczne, przedawnienie, koszty, podpis i załączniki](references/sekcje-tematyczne.md).

Badanie prawne pozostaje obowiązkowe. Jeśli nazwane konektory nie są dostępne, potwierdź tekst i brzmienie przepisu w urzędowym ELI lub ISAP, a orzecznictwo w SAOS albo oficjalnej bazie sądu. Gdy nie można sprawdzić źródła, oznacz lukę i nie przedstawiaj projektu jako zweryfikowanego.

### Checklist formalny (art. 126 + 187 KPC):
- [ ] Oznaczenie sądu
- [ ] Imiona, nazwiska/nazwy stron, adresy, PESEL/KRS/NIP
- [ ] Oznaczenie rodzaju pisma („POZEW")
- [ ] Dokładnie określone żądanie (petitum)
- [ ] Wartość przedmiotu sporu (w sprawach majątkowych)
- [ ] Data wymagalności roszczenia
- [ ] Wskazanie faktów + dowodów
- [ ] Oświadczenie o mediacji
- [ ] Podpis
- [ ] Lista załączników

### Checklist merytoryczny:
- [ ] Każde roszczenie ma podstawę prawną
- [ ] Każda przesłanka normy prawnej jest zaadresowana w subsumpcji
- [ ] Każde twierdzenie faktyczne ma dowód
- [ ] Powołano aktualne orzecznictwo (SAOS; sygnatury i daty zweryfikowane w źródle, citator sprawdzony)
- [ ] Powołano aktualne przepisy (`ustawy_artykul` + `ustawy_cytat`; tekst jednolity i ELI podane, nowelizacje sprawdzone w urzędowym ELI)
- [ ] Odniesiono się do przedawnienia
- [ ] Odniesiono się do właściwości sądu
- [ ] Poprawnie obliczono opłatę sądową
- [ ] Antycypowano główne zarzuty pozwanego

### Checklist strategiczny:
- [ ] Roszczenia ułożone hierarchicznie (główne → ewentualne)
- [ ] Argumentacja płynna i logicznie spójna
- [ ] Brak powtórzeń i brak luk argumentacyjnych
- [ ] Pozew jest wyczerpujący — nie pominięto żadnego istotnego argumentu
