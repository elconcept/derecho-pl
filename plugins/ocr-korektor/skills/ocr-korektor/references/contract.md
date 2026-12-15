# Kontrakt techniczny i kontrola jakości

## Środowisko i wykonanie

Plugin jest pakietem skills-only z deterministycznym skryptem Python. Nie ma własnego serwera OCR ani zewnętrznego API; semantyczna analiza obrazu, korekta transkrypcji i plan grupowania należą do modelu, a zapis i mierzalna walidacja do skryptu. Uruchom dołączony `scripts/ocr_pdf.py` w bezpiecznym środowisku obliczeniowym z dostępem do załącznika. Jeśli pliki skill są udostępnione jako treść, odczytaj dokładny skrypt z zasobu i zapisz go bez zmian do katalogu roboczego. Nie zastępuj go nieweryfikowalnym pseudokodem. Przed rekonstrukcją odczytaj SKILL.md, kontrakt i format planu oraz uzyskaj dokładny skrypt z tej wersji pluginu. Po błędzie odczytu ponów próbę raz; jeśli nadal nie można uzyskać dostępu, zatrzymaj workflow i podaj błąd. Zakaz procedury zastępczej i deklarowania v4 bez wykonania dołączonego skryptu oraz walidatora.

Zależności: Python 3, PyMuPDF (`fitz`), pypdf, pdfminer.six, pypdfium2, Pillow; Poppler (`pdftotext`, `pdfinfo`) zalecany. Używaj dostępnego fontu Unicode TrueType, preferowany Liberation Sans Regular, bez dołączania plików fontów. `--font` wskazuje zainstalowany font, jeżeli domyślny nie zawiera potrzebnych znaków. W razie braku zależności ujawnij to, nie udawaj wykonania. Nie używaj sieci do przekazywania dokumentu.

Przykładowe polecenia (podstaw rzeczywiste ścieżki):

```bash
python scripts/ocr_pdf.py inspect input.pdf --work work
python scripts/ocr_pdf.py overlay input.pdf --plan layout.json --work work/proposal
python scripts/ocr_pdf.py build input.pdf --plan layout.json --work work --output input_OCR.pdf --md input_OCR.md
```

`inspect` zapisuje obrazy i `inspection.json`, w tym SHA256 i geometrię wejścia. `overlay` daje pomarańczowe ramki grup, niebieskie ramki wierszy i fioletowe ramki podrzędnych Figure. Dla nowych dokumentów wymagany jest `ocr-layout-v2`; `--legacy-v1` służy wyłącznie do jawnego odtworzenia wcześniej zatwierdzonego planu v1, nigdy do obejścia błędu v2. `build` zapisuje kandydat w `work/candidate.pdf`; jeśli walidacja nie przejdzie, nie przenosi go do docelowego pliku. Kod 1 = błąd/preflight, kod 2 = nieudana walidacja, kod 0 = sukces. Używaj nowej ścieżki wyjścia, nigdy nadpisania wejścia. Na końcu skontroluj także `actual-overlay/`, nie tylko nakładkę planu.

## Niezmienniki

1. Zachowaj źródłowy obraz i wszystkie strony. Nie rasteryzuj ponownie istniejącej grafiki. Skrypt usuwa wyłącznie tekst `Tr=3` i stare znaczniki struktury z głównych strumieni stron; inne operacje grafiki i zasoby pozostają. Weryfikuje sumy zdekodowanych strumieni obrazów i masek oraz identyczność renderów w dwóch silnikach.
2. Rekonstruuj ukrytą warstwę tekstową z osadzonym fontem Unicode: BDC/MCID, kolejność fizycznych wierszy w logicznych grupach, poprawne odwołania w `ParentTree`, natywne BBox grup, `/ActualText` i `/Alt`. Dzieci wielowierszowych grup to `/Span` oraz podrzędne `/Figure`; BBox wierszy wynika z geometrii znaków, a nie z nieprawidłowego atrybutu Layout na Span. Wewnętrzny tekst jest niewidoczny (`3 Tr`). Jedna fizyczna linia = jeden obiekt tekstowy w odpowiedniej pozycji; kilka segmentów w obrębie jednej linii tylko w celu odzwierciedlenia jej rzeczywistej struktury.
3. Nie ograniczaj audytu do drzewa. `pdfminer.six` z domyślnymi parametrami musi zwracać dokładnie oczekiwane grupy (pojedyncze LF między fizycznymi wierszami, jeden pusty wiersz pomiędzy grupami). Porównanie pomija jedynie końcowe separatory strony. PyMuPDF `sort=False` musi zwracać dokładne fizyczne wiersze w kolejności; PDFium i Poppler `-raw` muszą zwracać identyczną sekwencję tokenów. Domyślny Poppler (`pdftotext` bez `-raw`) nie jest bramką; geometria wielokolumnowa może być interpretowana inaczej. Nie deklaruj, że każdy ekstraktor zwróci identyczną liczbę spacji lub pustych linii.
4. Puste pola jako `..` mają charakter jawnego znacznika transkrypcji, nie treści wypełnienia. Korekta nie może zmieniać dat, nazw, numerów ani znaczenia. Rozpoznane znaki są weryfikowane wizualnie przez model; sam walidator sprawdza zgodność z planem, a nie prawdziwość jego transkrypcji.
5. Nie dodawaj tekstu do PDF dla czysto graficznej informacji. Dla obszaru grafiki w skanie `/Alt` jest przypisany do grupy `Figure`; gdy brak rozpoznanego tekstu, jest to niepaintujący znacznik obszaru z BBox, a nie osobny wycięty obraz. Nie deklaruj formalnej zgodności dostępnościowej PDF/UA. Dla skreśleń wymagaj `/Figure` bez OCR i bez `/ActualText`, `/Alt` o postaci `[skreślono] <treść>`, zachowania skreślenia w MD. Podrzędne Figure umożliwiają opis skreślenia lub podpisu w tej samej grupie; nie nadpisuj całej grupy `/ActualText`, który ukryłby opisy dzieci. Czytelny podpis pozostaje tekstem bez tagu w OCR.
6. Rejestruj pola według ich funkcji, nie liczby linii. Każde samodzielne aktywne puste pole ma jedno `..`; pole wypełnione (także częściowo), nieczytelne i nieaktywne nie ma `..`. Wartość nieczytelna ma `??` dla każdej rozróżnialnej jednostki. `field_id` musi jednoznacznie wiązać wartości, etykiety i fizyczne wiersze w jednej grupie; etykieta pod wartością ma wystąpić bez pustego wiersza. Rejestr pól i ich statusy zatwierdza użytkownik wraz z planem; walidator sprawdza jego wewnętrzną spójność, nie rozpoznaje formularza z obrazu. Zabronione są tagi opisowe w OCR i sztuczne separatory `|` (znak istniejący na skanie wymaga `literal_pipe: true`).
7. Dodatkowo odczytaj tekst z rzeczywistego drzewa struktury do `extraction/*-native.txt`. Sprawdź jego zgodność z zatwierdzonymi grupami, kolejność dzieci, powiązania ParentTree i brak `/ActualText` dla skreśleń. Nie jest to zastępstwo za surowy PDFMiner. Bramka PDFMiner z punktu 3 pozostaje obowiązkowa. Walidator odrzuca m.in. niepowiązane `..`, wartości pustych pól inne niż pojedyncze `..`, znaczniki przy polach wypełnionych, wartości pól nieaktywnych, brak etykiety deklarowanej w grupie, przeniesienie field_id między grupami, skreślenia zapisane w tekście Figure i tagi w OCR.

## Kryteria odbioru (DoD)

- Porównanie SHA256 źródła przed i po; niezmienione obrazy i maski; identyczność renderów PyMuPDF 144/200 DPI oraz PDFium 200 DPI, wszystkie strony.
- `StructTreeRoot`, `ParentTree`, MCID, typy, `/Alt` i `/ActualText` zgodne z zatwierdzonym planem; brak ostrzeżeń `pdfinfo -struct-text`, gdy Poppler jest dostępny.
- Zwarte logiczne grupy, rzeczywiste fizyczne BBox wierszy, zgodność tekstu i kolejności w każdym przetestowanym ekstraktorze zgodnie z jego kryterium. Kontrola obrazu i nakładek pozostaje obowiązkowa.
- Wyniki ekstrakcji w `work/extraction/` są rzeczywistymi surowymi wynikami, nie rekonstruowanym tekstem planu. `expected.txt` jest osobnym plikiem porównawczym. Nie myl ich w raporcie.
- `validation.json`: `pass: true`. Jeśli część narzędzi nie jest dostępna, podaj jawnie, których nie użyto. Weryfikuj raport, nie zakładaj wyniku z kodu.

## Ograniczenia i reakcja na błędy

Zakres wersji 1.1: skany rastrowe z ukrytym tekstem lub bez niego. Nie wolno automatycznie usuwać tekstu widocznego (w tym tekstu natywnego), podpisów cyfrowych, formularzy AcroForm, adnotacji, linków, warstw OCG, tekstu ani oznaczonej treści wewnątrz obiektów Form XObject. Takie przypadki są zatrzymywane przez preflight; opisz potrzebę osobnej procedury zachowania ich integralności. Dokumenty wymagające nietypowej składni strumieni również mogą nie przejść. Nie obchodź zabezpieczeń przez rasteryzację lub usunięcie ważnych elementów.

Różne ekstraktory budują własną geometrię: nie gwarantuje się uniwersalnej rekonstrukcji wszystkich złożonych układów. Jeśli PDFMiner rozdziela grupy przy fizycznym odstępie, najpierw sprawdź font, szerokość, wysokość, rzeczywiste linie bazowe, segmenty i kolejność. Dopuszczalne są małe korekty typograficzne zgodne z rzeczywistą grafiką, nie zniekształcenia układu. Jeśli grupowanie i zgodność geometrii są sprzeczne, pozostaw kandydat wyłącznie w katalogu roboczym i raportuj nierozwiązane kryterium. Nie oznaczaj takiego wyniku jako wzorcowego.

Nie przechowuj prywatnych dokumentów jako zasobów pluginu. Wszystkie dane wejściowe i plany użytkownika pozostają artefaktami bieżącego zadania.
