# Regresja standardu v4 — wersja 1.0.0

Test wykonany na zaakceptowanym przez użytkownika wzorcu w trakcie budowy pluginu. Źródłowy dokument, jego treść, sumy kontrolne i rzeczywisty plan nie są częścią pakietu.

- Oryginalny skan jednokartkowy z istniejącą warstwą OCR: przebudowany od źródła przez skrypt ogólny na podstawie zatwierdzonego planu v4. 11 grup, 36 fizycznych wierszy, 18 znaczników pustych pól. PDFMiner: zgodność z tekstem v4 (z pominięciem wyłącznie końcowego separatora strony). PyMuPDF: identyczne wiersze. PDFium i Poppler raw: identyczna kolejność tokenów. Natywna struktura bez ostrzeżeń Poppler, identyczne rendery w trzech porównaniach, niezmienione strumienie obrazów. Wszystkie kontrole walidatora PASS.
- Dodatkowy syntetyczny skan dwustronicowy, zawierający dwie kolumny, pola puste i nietekstową grafikę z Alt: 10 grup, 20 fizycznych wierszy. Wszystkie kontrole walidatora PASS.

Testy nie są gwarancją, że dowolny dokument osiągnie wszystkie kryteria bez iteracji i ręcznej kontroli semantycznej. Za wzorcowy uznaje się wynik dopiero po przejściu bramki dla konkretnego wejścia.

## Wersja 1.1.0 — semantyka formularza i skreślenia

Uruchom testy ogólne `python scripts/test_semantics.py` (18 testów). Generują własny skan syntetyczny, sprawdzają v2, zapis z podrzędnym Figure, rzeczywiste odczyty PDF, brak skreślonej treści w OCR, odrzucanie błędnych statusów/markerów, brak etykiet, tagi i separatory, oraz bramkę odmowy przy konflikcie geometrii z PDFMiner.

- 18/18 testów syntetycznych PASS. Historyczny wzorzec v4 odtworzony od pierwotnego skanu: 13/13 kontroli PASS i identyczny tekst PDFMiner (z pominięciem separatorów końca strony). Zgodność historyczną sprawdzono w jawnym trybie `--legacy-v1`.
- Nowy formularz z przekazaną przez użytkownika oczekiwaną transkrypcją: 7 grup, 24 wiersze, 15 pól, 3 podrzędne Figure. 12/13 kontroli PASS, w tym dokładna zgodność odczytu z rzeczywistego drzewa, PyMuPDF, PDFium i Poppler raw zgodnie z kontraktem, brak zmian obrazu. Domyślny PDFMiner nadal przestawia wiersze i dzieli grupy na podstawie fizycznych odstępów; bramka zwraca FAIL i nie publikuje kandydata jako poprawionego PDF. Nie wolno uznać tego wyniku za pełne przejście testu dokumentu. Nie rozwiązuj konfliktu kosztem geometrii ani nie podmieniaj odczytu PDFMiner odczytem drzewa lub MD.

Żaden rzeczywisty dokument ani jego plan nie jest częścią pakietu.
