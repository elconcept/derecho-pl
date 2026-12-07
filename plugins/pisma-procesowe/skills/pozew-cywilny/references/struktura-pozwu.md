## Faza 3: Generowanie pozwu — STRUKTURA DOKUMENTU
Pozew generuj jako plik .docx przy użyciu skilla docx (npm docx-js). Zastosuj poniższą strukturę — KAŻDA sekcja jest obowiązkowa (chyba że wprost oznaczono inaczej).

### NAGŁÓWEK DOKUMENTU
```
[Miejscowość], dnia [data] r.

Sąd:                           Sąd [Rejonowy/Okręgowy] w [miasto]
                               [Wydział] Wydział Cywilny
                               Ul. [adres sądu]

Strona Powodowa:               [imię i nazwisko / firma]
                               [adres]
                               PESEL: [numer] / KRS: [numer]
                               e-mail: [email]

                               reprezentowany/-a przez:
                               [imię nazwisko pełnomocnika]
                               e-mail pełnomocnika: [email]
                               tel. pełnomocnika: [tel]
                               adres dla doręczeń: [adres kancelarii]

Strona Pozwana:                [nazwa / imię nazwisko]
                               [adres / siedziba]
                               KRS: [numer] / NIP: [numer]

Wartość przedmiotu sporu:      [kwota] zł (słownie: [kwota słownie])
```
**Zasady doboru sądu:**
- Sąd rejonowy: WPS ≤ 100.000 zł (art. 16 KPC) — chyba że sprawa należy do właściwości sądu okręgowego z art. 17 KPC
- Sąd okręgowy: WPS > 100.000 zł lub sprawa z art. 17 KPC
- Właściwość miejscowa ogólna: sąd miejsca zamieszkania/siedziby pozwanego (art. 27 KPC)
- Właściwość przemienna: np. sąd miejsca wykonania umowy (art. 34 KPC), sąd miejsca zamieszkania powoda w sprawach z czynności bankowych (art. 37² KPC)

### PETITUM (żądania)

Zacznij zawsze od formuły otwierającej:
> Działając w imieniu Strony Powodowej, na podst. pełnomocnictwa przedkładanego w załączeniu, niniejszym:

Następnie sformułuj żądania w następujący sposób:

**A. Roszczenie główne:**
> na podst. art. 187 § 1 pkt 1) k.p.c. w zw. z art. [podstawa materialnoprawna] wnoszę o zasądzenie od [pozwany] na rzecz [powód] kwoty: [kwota] zł (słownie: [słownie]), wraz z odsetkami ustawowymi za opóźnienie liczonymi od dnia [data wymagalności] r. do dnia zapłaty;

**B. Roszczenie ewentualne** (jeśli jest — wprowadź słowem „ewentualnie"):
> ewentualnie, w przypadku [warunek]:
> na podst. art. 187 § 1 pkt 1) k.p.c. w zw. z art. [alternatywna podstawa] wnoszę o [żądanie alternatywne];

**C. Roszczenie o ustalenie** (jeśli dotyczy — art. 189 KPC):
> na podst. art. 187 § 1 pkt 1) k.p.c. w zw. z art. 189 k.p.c. wnoszę o ustalenie [istnienia/nieistnienia] stosunku prawnego [opis stosunku] wynikającego z [dokument/umowa];

**D. Koszty procesu** (zawsze):
> na podst. art. 98 § 1 i § 1¹ k.p.c. wnoszę o zasądzenie od [pozwany] na rzecz [powód] zwrotu kosztów postępowania, wraz z odsetkami ustawowymi za opóźnienie liczonymi od dnia uprawomocnienia się orzeczenia do dnia zapłaty, w tym kosztów zastępstwa procesowego według norm przepisanych [ewentualnie: w wysokości dwukrotności norm przepisanych — uzasadnij nakładem pracy i złożonością sprawy] oraz opłat skarbowych od pełnomocnictw w wysokości [kwota] zł;

### WNIOSKI PROCESOWE
Po petitum, wnioski na podstawie art. 187 § 2 KPC:

**Wnioski dowodowe** — na podst. art. 235¹ k.p.c.:
> na podst. art. 235¹ k.p.c. wnoszę o dopuszczenie i przeprowadzenie dowodów z:

Dla każdego dowodu podaj:
1. Rodzaj dowodu (dokument, zeznania, opinia biegłego)
2. Cel dowodowy: „na fakty: [wyliczenie faktów do udowodnienia]"

Stosuj **wzorzec dowodowy (evidence anchoring)** — każde twierdzenie faktyczne kotwicz dowodem:

```
[Twierdzenie faktyczne].

Dowód:
- [dokument 1]
- [dokument 2]
- przesłuchanie Strony Powodowej

[Opcjonalnie — dowód warunkowy:]
Ewentualnie, na wypadek skutecznego zakwestionowania przez Stronę Pozwaną
[okoliczności], wnoszę o dopuszczenie dowodu z opinii biegłego sądowego
z zakresu [dziedzina] na fakty: [lista faktów].
```

Przykład struktury dowodowej w petitum:
```
1) dołączonych do Pozwu dokumentów, wskazanych w treści Uzasadnienia przy
   oznaczeniu „Dowód:", na fakty wskazane każdorazowo przy danym dowodzie;

2) przesłuchania Stron, ograniczonego do przesłuchania Strony Powodowej,
   na fakty: [lista faktów];

3) ewentualnie, na wypadek skutecznego zakwestionowania przez Stronę Pozwaną
   przedstawionych wyliczeń — opinii biegłego sądowego z zakresu [dziedzina],
   na fakty: [lista faktów];
```

**Wnioski organizacyjne** (opcjonalnie, ale zalecane):
- Wniosek o rozpoznanie sprawy w trybie zdalnym (art. 151 § 2 KPC)
- Wniosek o rozpoznanie sprawy pod nieobecność powoda
- Wniosek o zobowiązanie pozwanego do przedłożenia dokumentów (art. 187 § 2 pkt 3 KPC)
- Wniosek o zobowiązanie pozwanego do ustosunkowania się do twierdzeń (art. 205³ KPC)

### OŚWIADCZENIA PROCESOWE
Sekcja obowiązkowa, zawiera:

1. **Oświadczenie o mediacji** (art. 187 § 1 pkt 4 KPC):
   > oświadczam, że Strona Powodowa [podjęła / nie podjęła] próby mediacji/pozasądowego rozwiązania sporu [opis: wezwanie do zapłaty z dnia…, odpowiedź pozwanego / brak odpowiedzi]
2. **Oświadczenie o wezwaniu do zapłaty**:
   > oświadczam, że pismem z dnia [data] Strona Powodowa wezwała Stronę Pozwaną do [zapłaty/spełnienia świadczenia], wyznaczając [termin]. Strona Pozwana [nie odpowiedziała / odmówiła].
3. **Opłata sądowa**:
   > oświadczam, że wysokość opłaty sądowej od niniejszego Pozwu wynika z treści art. [13/13a/26/inne] ustawy o kosztach sądowych w sprawach cywilnych i wynosi [kwota] zł.
4. **Właściwość sądu**:
   > oświadczam, że niniejszy Sąd jest właściwy na podstawie art. [numer] k.p.c. (miejscowo) oraz na podstawie art. [16/17] § [1] k.p.c. (rzeczowo).
5. **Wymagalność roszczenia** (art. 187 § 1 pkt 2 KPC):
   > oświadczam, że roszczenie Strony Powodowej stało się wymagalne w dniu [data], gdyż [uzasadnienie: upływ terminu płatności / doręczenie wezwania + upływ terminu / inne zdarzenie].

### UZASADNIENIE

To serce pozwu. Uzasadnienie składa się z następujących części, w tej kolejności:

#### I. STAN FAKTYCZNY

Przedstaw fakty chronologicznie, z następującymi zasadami:

1. **Każde twierdzenie faktyczne natychmiast popieraj dowodem** (evidence anchoring):
   > W dniu [data] Strona Powodowa zawarła ze Stroną Pozwaną umowę [typ umowy] nr [numer].
   >
   > Dowód:
   > - Umowa z dnia [data]
   > - przesłuchanie Strony Powodowej

2. **Używaj precyzyjnego języka prawniczego** — nie „podpisał umowę" lecz „zawarł umowę"; nie „nie zapłacił" lecz „nie spełnił świadczenia pieniężnego"

3. **Buduj narrację od ogółu do szczegółu:**
   - Kontekst zawarcia stosunku prawnego
   - Treść istotnych postanowień
   - Przebieg wykonywania zobowiązań
   - Moment powstania sporu
   - Działania podjęte przed wniesieniem pozwu

4. **Ustal status stron** — jeśli powód jest konsumentem, wyraźnie to zaznacz, bo otwiera to ochronę z art. 385¹ KC i Dyrektywy 93/13/EWG:
   > Strona Powodowa zawarła ww. umowę działając w charakterze konsumenta w rozumieniu art. 22¹ k.c., tj. dokonując czynności prawnej niezwiązanej bezpośrednio z jej działalnością gospodarczą lub zawodową.

#### II. ARGUMENTACJA PRAWNA — METODA SUBSUMPCJI WARSTWOWEJ

To najważniejsza część pozwu. Stosuj metodę **subsumpcji warstwowej** — każdy argument budowany jest jako łańcuch:

```
TEZA → NORMA PRAWNA → SUBSUMPCJA → ORZECZNICTWO → KONKLUZJA
```

**Krok 1: Sformułuj tezę prawną** — co chcesz udowodnić w danej sekcji
> Klauzula [opis] zawarta w § [X] Umowy stanowi niedozwolone postanowienie umowne w rozumieniu art. 385¹ § 1 k.c.

**Krok 2: Przypomnij normę prawną** — zacytuj lub sparafrazuj przepis
> Zgodnie z art. 385¹ § 1 k.c., postanowienia umowy zawieranej z konsumentem nieuzgodnione indywidualnie nie wiążą go, jeżeli kształtują jego prawa i obowiązki w sposób sprzeczny z dobrymi obyczajami, rażąco naruszając jego interesy. Dla uznania postanowienia za niedozwolone muszą zatem zostać spełnione łącznie następujące przesłanki: (1) umowa zawarta z konsumentem, (2) postanowienie nieuzgodnione indywidualnie, (3) kształtowanie praw i obowiązków sprzecznie z dobrymi obyczajami, (4) rażące naruszenie interesów konsumenta.

**Krok 3: Dokonaj subsumpcji** — przyporządkuj fakty do każdej przesłanki
> Ad. (1) Status konsumenta: Jak wskazano w części Stan Faktyczny, Strona Powodowa zawarła Umowę w celach niezwiązanych z działalnością gospodarczą (Dowód: przesłuchanie Strony Powodowej). Przesłanka spełniona.
>
> Ad. (2) Brak indywidualnego uzgodnienia: Umowa została zawarta na wzorcu stosowanym przez Stronę Pozwaną. Strona Powodowa mogła jedynie zaakceptować zaproponowane warunki; w innej sytuacji — przy braku akceptacji — nie doszłoby do zawarcia Umowy (Dowód: przesłuchanie Strony Powodowej, wzorzec umowy). Zgodnie z art. 385¹ § 3 k.c. nieuzgodnione indywidualnie są te postanowienia umowy, na których treść konsument nie miał rzeczywistego wpływu. Ciężar dowodu, że postanowienie zostało uzgodnione indywidualnie, spoczywa na Stronie Pozwanej (art. 385¹ § 4 k.c.). Przesłanka spełniona.
>
> [analogicznie dla pozostałych przesłanek]

**Krok 4: Wzmocnij orzecznictwem** — cytuj orzeczenia uzyskane z SAOS (po `saos_cite_check`)
Stosuj **wzorce integracji orzecznictwa** — dobierz odpowiedni wzorzec do kontekstu:

*Orzeczenie jako potwierdzenie tezy:*
> Powyższe stanowisko znajduje potwierdzenie w orzecznictwie Sądu Najwyższego. W wyroku z dnia [data] r. (sygn. akt [sygnatura]) Sąd Najwyższy wskazał, że „[cytat z tezy orzeczenia]". Przenosząc powyższe rozważania na grunt niniejszej sprawy, nie ulega wątpliwości, że [zastosowanie do konkretnego stanu faktycznego].

*Orzeczenie TSUE jako wykładnia prounijna:*
> W kontekście prounijnej wykładni prawa krajowego wskazać należy na wyrok Trybunału Sprawiedliwości Unii Europejskiej z dnia [data] r. w sprawie [C-XXX/XX], w którym Trybunał orzekł, że „[cytat]". Z powyższego judykatu wynika zatem, że [zasada prawna], co w niniejszej sprawie oznacza [zastosowanie].

*Spójna linia orzecznicza:*
> Stanowisko to jest konsekwentnie prezentowane w orzecznictwie — por. wyrok SN z [data] r., sygn. [X]; wyrok SN z [data] r., sygn. [Y]; wyrok SA w [miasto] z [data] r., sygn. [Z]. W żadnym z przywołanych orzeczeń sąd nie zakwestionował [tezy], co potwierdza ugruntowany charakter prezentowanej wykładni.

**Krok 5: Sformułuj konkluzję cząstkową**
> W świetle powyższego nie ulega wątpliwości, że sporna klauzula stanowi niedozwolone postanowienie umowne, które nie wiąże Strony Powodowej.

### Wzorce fraz przejściowych między argumentami:

| Funkcja | Frazy |
|---------|-------|
| Wprowadzenie argumentu głównego | „W pierwszym rzędzie wskazać należy, że…", „Fundamentalne znaczenie ma…" |
| Przejście do kolejnego argumentu | „Dalej wskazać należy, że…", „Niezależnie od powyższego…", „Ponadto…" |
| Wzmocnienie argumentu | „Powyższe stanowisko znajduje potwierdzenie w…", „Warto w tym miejscu przywołać…" |
| Konkluzja cząstkowa | „W świetle powyższego…", „Z powyższego wynika zatem…", „Prowadzi to do jednoznacznego wniosku…" |
| Subsumpcja | „Skoro zatem…", „Przenosząc powyższe rozważania na grunt niniejszej sprawy…" |
| Antycypowanie zarzutu | „Uprzedzając spodziewaną argumentację Strony Pozwanej…", „Na marginesie, nawet gdyby Strona Pozwana podniosła zarzut…" |
| Argument a contrario | „A contrario…", „Wprost przeciwnie…" |
| Argument z celu przepisu | „Celem tego przepisu jest…", „Ratio legis omawianej regulacji sprowadza się do…" |
| Argument z hierarchii źródeł | „W kontekście prounijnej wykładni prawa krajowego…" |
| Pewność | „prowadzi do jednoznacznego wniosku", „nie ulega wątpliwości", „oczywistym jest" |
| Ostrożna teza | „w ocenie Strony Powodowej", „jak się wydaje", „zasadne jest twierdzenie" |

### Hierarchia źródeł prawa w argumentacji:
Przy budowaniu argumentacji przestrzegaj następującej hierarchii cytowania:

1. **Prawo UE** (jeśli sprawa ma wymiar unijny): Traktaty, Dyrektywy, Rozporządzenia → wyroki TSUE → opinie Rzeczników Generalnych
2. **Konstytucja RP** (jeśli sprawa dotyczy praw konstytucyjnych) → wyroki TK
3. **Ustawy polskie** (KC, KPC, ustawy szczególne) → uchwały SN → wyroki SN → wyroki sądów apelacyjnych → wyroki sądów okręgowych
4. **Doktryna** (komentarze, monografie) — jako uzupełnienie, nie jako samodzielna podstawa

### Techniki argumentacyjne do zastosowania:
**1. Sylogizm prawniczy** (obowiązkowy dla każdego roszczenia):
```
Przesłanka większa: Norma prawna (art. X stanowi, że jeśli A i B, to C)
Przesłanka mniejsza: Stan faktyczny (w niniejszej sprawie zachodzi A i B)
Wniosek: Konsekwencja prawna (zatem zachodzi C)
```

**2. Argument z precedensu** — pokaż spójność linii orzeczniczej:
> Stanowisko to jest konsekwentnie prezentowane w orzecznictwie — por. wyrok SN z [data], sygn. [X]; wyrok SA w [miasto] z [data], sygn. [Y]; wyrok SO w [miasto] z [data], sygn. [Z].

**3. Argument teleologiczny** — odwołaj się do celu regulacji. Stosuj **wzorzec argumentu z celu przepisu**:

```
Celem art. [X] jest [opis celu regulacji — np. ochrona konsumenta jako
strony słabszej stosunku prawnego]. Jak wskazał Sąd Najwyższy w [orzeczeniu],
wymóg [opis wymogu] musi podlegać wykładni rozszerzającej, gdyż tylko taka
interpretacja realizuje ratio legis omawianej regulacji. Wąska wykładnia,
na którą mogłaby powoływać się Strona Pozwana, prowadziłaby do
zniweczenia ochronnego celu przepisu.
```

**4. Argument systemowy** — pokaż spójność z innymi przepisami. Stosuj **wzorzec argumentu z wykładni systemowej**:

```
Wykładnia ta jest spójna z systematyką [aktu prawnego]. Art. [X] stanowi,
że [treść], natomiast art. [Y] przewiduje, że [treść]. Czytane łącznie,
przepisy te tworzą spójny mechanizm [opis mechanizmu]. Przyjęcie odmiennej
interpretacji prowadziłoby do wewnętrznej sprzeczności systemu prawa,
gdyż [opis sprzeczności].
```

**5. Argument komparatystyczny** — porównanie z innymi jurysdykcjami (opcjonalnie, wzmacniająco):
> Warto zauważyć, że analogiczne rozwiązanie przyjęto w [jurysdykcja], gdzie [opis rozwiązania].

**6. Prewencyjne odparcie zarzutów** — antycypuj argumenty pozwanego:
> Uprzedzając spodziewaną argumentację Strony Pozwanej, jakoby [opis zarzutu], wskazać należy, że argumentacja ta jest bezzasadna, albowiem [odparcie]. Potwierdza to [orzecznictwo/przepis].

