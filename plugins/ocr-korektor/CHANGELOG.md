# CHANGELOG

## 1.1.3

- Zachowuje niepaintujące operatory `cm`, `w` i `M` wewnątrz `BT/ET`, w ich oryginalnym porządku, tak aby grafika po tekście odziedziczyła te same ustawienia. Waliduje typ, liczbę i wartości operandów.
- Uwzględnia poprawne ustawienie fontu `Tf` poza `BT/ET`; nadal usuwa wyłącznie warstwę tekstową bez efektów widocznych. Operatory rysujące, nieobsługiwany stan grafiki i tekst inny niż tryb 3 pozostają podstawą odmowy.

## 1.1.2

- Uwzględnia tryb renderowania tekstu ustawiany przez `Tr` poza `BT/ET`, z zachowaniem przywracania stanu przez `q/Q`. Usunięcie tekstu nadal wymaga trybu 3 dla każdej instrukcji rysującej tekst. Nieprawidłowa wartość trybu i inne operatory tekstowe występujące poza `BT/ET` nadal blokują przepisanie.
- Odrzucenie operatora zawiera numer strony i nazwę instrukcji. Bez zmian w kontroli obrazu, ekstrakcji i dokumentów interaktywnych lub podpisanych.

## 1.1.1

- Zachowuje operatory koloru urządzenia `g/G`, `rg/RG` i `k/K` występujące wewnątrz `BT/ET` starego niewidocznego OCR. Kolor jest stanem grafiki i może obowiązywać także po `ET`; operatorów nie usuwamy. Pozostałe nieobsługiwane operatory nadal blokują przepisanie.
- Raport niezgodności PDFMiner rozróżnia separatory grup, łamanie wierszy/białe znaki, kolejność i tekst/tokenizację oraz podaje pierwszą różniącą się linię. Niezgodność nadal blokuje wynik; porównanie obrazów, renderów i ekstrakcji nie jest poluzowane.
- Testy regresji obejmują dziedziczenie koloru przez grafikę, odmowę dla widocznego tekstu i innych operatorów oraz niezmienioną bramkę PDFMiner.

## 1.1.0

Wprowadzono osiem zatwierdzonych zmian; zachowano tożsamość pluginu, zakres działania, dotychczasowy silnik i warunki integralności obrazu.

1. Bramka dostępu: odczyt SKILL.md, kontraktu, formatu planu i oryginalnego skryptu jako warunek rozpoczęcia. Jedna ponowna próba, następnie stop; zakaz własnej implementacji zastępczej. Dotychczasowy defaultPrompt zachowano, dopisując bramkę w obu manifestach i metadanych skilla.
2. Wartość i etykieta pola należą do tej samej grupy, w kolejności wynikającej z formularza. Walidator sprawdza powiązania, położenie etykiety względem wartości i nie pozwala rozdzielać jednego field_id między grupami.
3. Pole semantyczne, nie linia wykropkowania: dokładnie jeden znacznik `..` dla samodzielnego, aktywnego pola całkowicie pustego; zakaz przy wpisie, w niewykorzystanej części pola wielowierszowego i wariancie nieaktywnym. Walidator wymaga przypisania każdego `..` do wartości zarejestrowanego pustego pola.
4. Zwarte bloki wielowierszowe z osobnymi BBox fizycznych wierszy: jeden LF wewnątrz, dwa LF między niezależnymi grupami. Nie zmieniono bramki rzeczywistej ekstrakcji PDFMiner ani tolerancji geometrii.
5. Skreślenie ma własny podrzędny lub samodzielny `/Figure` i `/Alt` postaci `[skreślono] <treść>`, bez OCR/ActualText. MD zachowuje skreślenie. Dla wariantów formularza OCR zawiera wyłącznie wariant nieskreślony. Walidator kontroluje brak tekstu wewnątrz Figure i powtórzenie skreślonej frazy w nakładającym się wierszu.
6. Metajęzyk wyłącznie w Alt/MD. Czytelny podpis w OCR bez tagu; zakaz tagów opisowych i sztucznych separatorów `|`. Rzeczywista kreska ze źródła wymaga jawnego oznaczenia `literal_pipe: true`.
7. `??` dla każdej rozróżnialnej nieczytelnej jednostki, `..` wyłącznie dla braku wpisu. Rozdzielono statusy filled, empty, unreadable, inactive.
8. Rozszerzenie skryptu: `ocr-layout-v2`, rejestr `fields`, zakresy `field_refs`, podrzędne `figures`, zapis i kontrola hierarchii ParentTree/MCID, zachowanie własnych BBox i Alt, odczyt rzeczywistego drzewa PDF do pliku `*-native.txt` jako dodatkowa kontrola, nowe testy pozytywne i negatywne. Odczyt drzewa nie zastępuje istniejącej bramki PDFMiner. Wcześniejszy zatwierdzony plan v1 można jawnie odtworzyć przez `--legacy-v1` wyłącznie w celu zachowania zgodności historycznej, nigdy w celu ominięcia walidacji nowego dokumentu.

## Wyniki testów 1.1.0

- 18/18 testów syntetycznych (w tym zapis PDF/MD, niezależne ekstraktory, pola i skreślenia, zatrzymanie wyniku przy konflikcie geometrii i grupowania).
- Zaakceptowany historyczny wzorzec v4: odtworzenie 11 grup i 36 fizycznych wierszy, 18 historycznie zatwierdzonych znaczników pustych pól, zgodność PDFMiner z tekstem wzorcowym z pominięciem wyłącznie końcowych separatorów strony; 13/13 kontroli PASS.
- Nowy skan formularza: 7 grup, 24 wiersze, 15 pól, 3 podrzędne Figure. Natywna ekstrakcja dokładnie zgodna z oczekiwaną transkrypcją, PyMuPDF zgodny wiersz po wierszu, PDFium i Poppler raw zgodne token po tokenie. Obrazy i rendery identyczne. PDFMiner z ustawieniami domyślnymi zmienia kolejność części wierszy i rozbija logiczne grupy na podstawie odstępów geometrycznych: 12/13 kontroli PASS, 1 FAIL. Kod wyjścia 2, brak zatwierdzonego pliku wynikowego. Nie osłabiono bramki i nie zdeformowano geometrii w celu uzyskania PASS.

Brak danych użytkownika, rzeczywistych dokumentów, ich planów i skrótów kontrolnych w pakiecie. Brak gwarancji odczytu zasobów pluginu przez hosta; dodana bramka ogranicza nieautoryzowane obejścia, ale nie naprawia awarii platformy.
