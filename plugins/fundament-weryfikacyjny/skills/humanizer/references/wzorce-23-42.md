## FILLER I HEDGING

### 23. Frazy-wypelniacze (PL)
- "w celu osiagniecia tego" -> "zeby to osiagnac"
- "z uwagi na fakt, ze padalo" -> "bo padalo"
- "w chwili obecnej" / "na dzien dzisiejszy" -> "teraz" / "dzis"
- "w przypadku, gdy potrzebujesz pomocy" -> "jesli potrzebujesz pomocy"
- "system posiada mozliwosc przetwarzania" -> "system moze przetwarzac"
- "nalezy zaznaczyc, ze dane pokazuja" -> "dane pokazuja"
- "w oparciu o" (naduzywane) -> "na podstawie" / "wedlug"

### 24. Nadmierne asekuranctwo
**Zle:** Mozna by potencjalnie argumentowac, ze polityka byc moze ma pewien wplyw na wyniki.
**Dobrze:** Polityka moze wplywac na wyniki.

### 25. Generyczne pozytywne zakonczenia
**Zle:** Przyszlosc rysuje sie w jasnych barwach. Czekaja nas ekscytujace czasy. To krok w dobrym kierunku.
**Dobrze:** Firma planuje otworzyc dwa kolejne oddzialy w przyszlym roku.

### 26. Tropy autorytetu perswazyjnego
**Frazy-alarmy:** prawdziwe pytanie brzmi, u podstaw, w istocie, tak naprawde, co najwazniejsze, sedno sprawy, glebszy problem.
**Zle:** Prawdziwe pytanie brzmi, czy zespoly sie zaadaptuja. U podstaw chodzi o gotowosc organizacji.
**Dobrze:** Pytanie brzmi, czy zespoly sie zaadaptuja. To zalezy od tego, czy organizacja zmieni nawyki.

### 27. Zapowiadanie zamiast mowienia
**Frazy-alarmy:** przejdzmy do, zanurzmy sie w, rozlozmy to na czynniki pierwsze, oto co musisz wiedziec, bez zbednych wstepow.
**Zle:** Przejdzmy do tego, jak dziala cache. Oto co musisz wiedziec.
**Dobrze:** Cache dziala na kilku warstwach: zapytan, danych i routera.

### 28. Naglowek + zdanie powtarzajace naglowek
**Zle:** ## Wydajnosc \n Szybkosc ma znaczenie. \n Gdy strona jest wolna, uzytkownik odchodzi.
**Dobrze:** ## Wydajnosc \n Gdy strona jest wolna, uzytkownik odchodzi.

### 29. Kalki anglicyzmow (wzorzec polski, brak w oryginale EN)
**Slowa-alarmy:** dedykowany (zamiast "przeznaczony"), adresowac problem (zamiast "zajac sie"), w oparciu o (naduzycie), posiadac (zamiast "miec"), aplikowac (zamiast "stosowac/zglaszac sie"), kontent (zamiast "tresc"), bazowac na, rekomendowac, ewaluowac.
**Problem:** Polski tekst AI roi sie od kalk z angielskiego. Brzmia "korporacyjnie", nie naturalnie.
**Zle:** Dedykowane narzedzie pozwala adresowac problem w oparciu o dane.
**Dobrze:** To narzedzie rozwiazuje problem na podstawie danych.

## RYTM I SKLADNIA

Ta sekcja dotyczy calego tekstu, nie pojedynczych slow. To reguly redakcyjne, nie sposob na detektory: ten skill nie obiecuje "przejscia" zadnego testu i nie to jest jego celem. Nie dodawaj sztucznego szumu: podrzuconych literowek, wymuszonego slangu, celowo zlej interpunkcji.

### 30. Monotonny rytm zdan
**Problem:** tekst modelu czesto ma akapit zdan tej samej dlugosci i budowy.
**Reguła:** nie wymuszaj zmiennosci dlugosci zdan. Rytm wynika z tresci: krotkie zdanie tam, gdzie mysl jest krotka, dlugie tam, gdzie trzeba utrzymac warunek albo wyjatek. Jednostajny akapit to sygnal, zeby przeczytac go na glos, a nie polecenie, zeby ciac zdania na sile.

### 31. Czasowniki i przyslowki zamiast rzeczownikow i przymiotnikow
**Problem:** tekst modelu bywa rzeczownikowy i opisowy, ludzki - czasownikowy i dynamiczny.
**Reguła:** tnij nominalizacje - "dokonanie analizy" -> "przeanalizowac", "wdrozenie rozwiazania" -> "wdrozyc", "w celu realizacji" -> "zeby zrobic". Skracaj lancuchy przymiotnikow przed rzeczownikiem.
**Zle:** Przeprowadzenie kompleksowej weryfikacji dokumentacji jest istotnym elementem procesu.
**Dobrze:** Najpierw dokladnie sprawdzamy dokumenty. To one decyduja o reszcie.

### 32. Gestosc i roznorodnosc leksykalna
**Problem:** model upycha slowa tresciowe kosztem naturalnego "rusztowania" zdania albo kreci sie wokol waskiego slownictwa.
**Reguła:** nie wycinaj wszystkich slow funkcyjnych w pogoni za "gestoscia" - zdanie ma oddychac. Nie powtarzaj w kolko tego samego rzeczownika-klucza, ale tez nie podmieniaj go mechanicznie na synonimy (to wpada w #11). Pisz jak czlowiek, ktory zna temat i mowi o nim swobodnie.

### 33. Zakres emocji - nie tylko pozytywnie
**Problem:** AI ciagnie do tonu rownego i pozytywnego; ludzie wyrazaja szerszy zakres, w tym sceptycyzm, irytacje i watpliwosc.
**Reguła:** dopusc krytyke i chlodny dystans, jesli autor ja wyrazil - nie dopisuj opinii, ktorej w tekscie nie ma. "Tu widze ryzyko", "to mnie nie przekonuje" brzmi ludzko; "to ekscytujacy krok naprzod" brzmi jak AI. Laczy sie z #25 (generyczne pozytywne zakonczenia), ale dotyczy tonu calego tekstu.

### 34. Mechaniczne przejscia miedzy mysliami
**Problem:** AI laczy akapity formulkowymi spojnikami zamiast logika tresci.
**Slowa-alarmy (przejscia):** Co wiecej, Ponadto, Dodatkowo, W zwiazku z tym, Podsumowujac, Reasumujac (jako automatyczna klamra akapitu).
**Reguła:** usuwaj przejscia-wypelniacze; niech nastepna mysl wynika z poprzedniej trescia, nie etykieta. Pojedyncze "warto zauwazyc" lapie tez #7 - tu chodzi o nawyk klamrowania kazdego akapitu.

### 35. Ta sama regula w wiecej niz jednym miejscu
**Objaw:** identyczna zasada w README, SKILL.md i komentarzu, kazda w innej wersji. Przy zmianie jedna sie zestarzeje.
**Reguła:** jeden fakt ma jeden dom. Grepnij charakterystyczna fraze; zostaw jedno miejsce, reszte zamien na link.

### 36. Narracja historii zamiast stanu
**Slowa-alarmy:** wczesniej, teraz, juz nie, kiedys, przemianowane, przeniesione, po refaktorze, w PR #.
**Problem:** dokument opisuje droge, nie stan. Czytelnik za pol roku nie wie, co jest aktualne.

### 37. Adnotacje statusu w prozie
**Slowa-alarmy:** (zaimplementowane!), TODO w tekscie glownym, „w przyszlosci", „planowane", „na razie".
**Problem:** status gnije szybciej niz zdanie, w ktorym stoi. Nosnikiem statusu jest kod i manifest, nie akapit.

### 38. Reczne inwentarze tego, co generuje zrodlo
**Objaw:** lista plikow, tabel, testow, pakietow przepisana do prozy. Zestarzeje sie przy pierwszej zmianie.
**Reguła:** jesli zrodlo albo generator jest autorytatywny, linkuj do niego. Liczby w tekscie tylko z pomiarem i data.

### 39. Transkrypt rozumowania zamiast kontraktu
**Objaw:** komentarz albo sekcja opowiada krok po kroku, jak autor doszedl do rozwiazania, dowodzi oczywistych galezi, referuje odrzucone lokalne warianty.
**Problem:** czytelnik potrzebuje zobowiazania (co wchodzi, co wychodzi, co sie dzieje przy bledzie, kto jest wlascicielem), nie sciezki dojscia. Sciezka idzie do notatki decyzji, kontrakt zostaje przy kodzie.
**Zle:** Najpierw probowalem regexem, ale nie lapal ogonkow, wiec dodalem NFKC, a potem okazalo sie, ze...
**Dobrze:** Normalizacja NFKC przed dopasowaniem: bez niej „ł" i „l" sa rozne dla regexu. Alternatywy: [[notatka]].

### 40. Emfaza inflacyjna
**Objaw:** pogrubienie, KAPITALIKI albo „krytycznie" w co drugim zdaniu. Gdy wszystko jest wazne, nic nie jest.
**Reguła:** emfaza tylko dla klauzuli, ktora zmienia zachowanie (modalnosc, gwarancja negatywna, wyjatek).

### 41. Spec-speak w opisie tego, co juz dziala
**Slowa-alarmy:** powinien, powinno, bedzie, planujemy, kryteria akceptacji, plan migracji - w dokumencie opisujacym wdrozone zachowanie.
**Problem:** notatka o decyzji juz podjetej mowi w trybie warunkowym, wiec czytelnik nie wie, czy to jest, czy ma byc.
**Reguła:** wdrozone = czas terazniejszy, tryb oznajmujacy. Propozycja = osobny dokument ze statusem `proposed`.

### 42. Slowo-worek zamiast nazwy rzeczy
**Slowa do sprawdzenia (nie zakazane):** kontrakt, granica, ksztalt, powierzchnia, warstwa, bramka, mechanizm.
**Reguła:** zanim uzyjesz, zapytaj, czy dokladniejszy termin nie nazywa tego lepiej: „pola odpowiedzi" zamiast „ksztalt odpowiedzi", „walidacja JSON" zamiast „granica walidacji", „eksporty ESM" zamiast „ksztalt modulu". Zostaw slowo, gdy naprawde nazywa dokladny przedmiot (kontrakt = zobowiazanie miedzy stronami; granica = literalna granica procesu, sieci, bezpieczenstwa).

