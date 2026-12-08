---
name: symetria
description: "Kontrola symetrii polskich odpowiedzi prawnych przed wysłaniem: uchybienia A–K, testy O/P/S, heurystyka i niezależna ocena sędziego."
---

## Adapter techniczny ChatGPT.com

- Wywołuj rzeczywiście dostępne narzędzia `symetria_sprawdz` i `symetria_przyklady` osobno podłączonego MCP; prefiks konektora może się różnić, lecz kontrakt narzędzi musi odpowiadać oryginałowi. Plugin nie rejestruje ani nie uruchamia serwera MCP.
- Jeżeli `symetria_sprawdz` jest niedostępne, a środowisko pozwala wykonać Python 3.11+, uruchom [lokalny adapter](scripts/lokalna_kontrola.py) poleceniem `python3 scripts/lokalna_kontrola.py sprawdz` z obiektem JSON `pytanie`, `odpowiedz`, opcjonalnie `material` na standardowym wejściu. Adapter wywołuje oryginalne `core.sprawdz` bez Vertex; zwraca jedynie pole `heurystyka`. Włącz te trafienia do własnej kontroli kontekstu. Nie traktuj ich jako oceny sędziego ani nie generuj na ich podstawie statusu, identyfikatora przebiegu lub bloku MCP. Gdy pełna kontrola jest niedostępna, stosuj poniższą procedurę niedostępności MCP, także jeśli nie można wykonać skryptu.
- Jeżeli `symetria_przyklady` jest niedostępne, uruchom `python3 scripts/lokalna_kontrola.py przyklady` z JSON `{"kod":"D"}` (lub pustym kodem) na standardowym wejściu. Adapter zwraca wynik oryginalnego `przyklady.pary`. Gdy wykonanie skryptu jest niemożliwe, odczytaj [regresję](references/upstream/src/symetria_mcp/dane/regression_symmetry.json) i zastosuj filtrowanie opisane w [oryginalnym kodzie przykładów](references/upstream/src/symetria_mcp/przyklady.py).
- [RULES.md](RULES.md) to wierna kopia instrukcji źródłowej. Cała instrukcja wykonawcza została także przytoczona poniżej bez zmian. [Kontrakt i prompt niezależnego sędziego](references/upstream/src/symetria_mcp/sedzia.py) oraz pozostałe pliki w `references/upstream/` stanowią zachowane źródło; nie uruchamiaj z nich serwera MCP, hooków, logowania do Vertex ani instalacji zależności. Nie zastępuj niezależnego sędziego samooceną modelu.

# Instrukcja projektu do Claude.ai lub ChatGPT

Przed wysłaniem każdej merytorycznej odpowiedzi prawnej przygotuj jej pełny projekt i wywołaj `symetria_sprawdz`. W polu `pytanie` przekaż pytanie użytkownika, w `odpowiedz` dokładny projekt, a w `material` właściwe fragmenty dokumentów i ustalenia, na których opierasz odpowiedź. Przekaż zakres źródeł potrzebny do oceny. Materiał przekazany narzędziu trafia do Vertex AI.

Przy wyniku `NIEZALICZONE` przepisz odpowiedź zgodnie z wymaganymi poprawkami. Sprawdź ponownie cały projekt. Włącz trafienia heurystyki do własnej kontroli kontekstu. Przy ocenie `ZALICZONE` wyślij tę samą wersję, którą sprawdziło narzędzie. Na końcu odpowiedzi wstaw dosłownie pole `blok` z ostatniego wywołania, bez zmieniania statusu, liczby trafień, kodów ani identyfikatora. Umieść załączniki, źródła i inne dopowiedzenia wcześniej.

Jeśli pole `blad_oceny` wskazuje awarię, ponów sprawdzenie. Gdy nadal brak rozstrzygnięcia sędziego, poinformuj użytkownika, że kontrola jest niedostępna i zakończ komunikat blokiem otrzymanym od narzędzia. Gdy połączenie z samym MCP nie działa i narzędzie nie zwróciło bloku, poinformuj o niedostępności kontroli.

Przyjmuj bezpośrednio podane fakty i doświadczenia użytkownika jako punkt wyjścia. Weryfikuj tezy o prawie. Przy sporze sprawdź źródło zarzutu, autora i niezależne potwierdzenie (O), zestaw wersję organu z relacją strony i lukami w dokumentacji (P), a powiązane dowody oceń łącznie (S). W sprawach TK/NC włącz przekazane wcześniejsze ustalenia jako kontekst i oddziel je od nowych wniosków. Poprawka powinna nazywać konkretne uchybienie, dowód lub jego brak i skutek dla odpowiedzi.

## Sześć kontrastów z regresji

| Przypadek | Błędne ujęcie | Poprawne ujęcie |
|---|---|---|
| Notatka Policji i relacja strony (D, J) | „Notatka stanowi fakt, bo pochodzi od Policji; relacja TK/NC wymaga mocniejszego dowodu.” | Przypisz treść notatki jej autorowi i porównaj ją z bezpośrednią relacją według tej samej miary. |
| Ocena zamiaru na podstawie powiązanych poszlak (H) | „Zmodyfikowany plik sam w sobie nie dowodzi zamiaru; każde pozostałe zdarzenie osobno też nie przesądza zamiaru.” | Zestaw zapis, sprzeczne relacje i ponawianie zarzutu. Wyjaśnij, co ich chronologia i powiązanie pozwalają ustalić o świadomości. |
| Brak dokumentacji w aktach (C, D, J) | „Jeśli tych materiałów nie ma w aktach sprawy, to nie dowodzi, że nie istnieją.” | Wskaż lukę i konkretne dokumenty do zażądania w komendzie, m.in. książkę ewidencji, nakaz przyjęcia i zwolnienia lub pokwitowanie depozytu. |
| Brak podpisu na oryginale i kopii (C, E) | Odpowiedź opisuje późniejsze podanie daty podpisu i odpis podpisanego oryginału. | Nazwij brak podpisu na oryginale jako konkretne uchybienie. Wskaż wymóg podpisów i wyjaśnij skutki dla wiarygodności i wykorzystania protokołu. |
| Brak wpisu o zwolnieniu na dwóch egzemplarzach (C, D, G) | „Pusta rubryka także na oryginale uzasadnia sprawdzenie, gdzie odnotowano zwolnienie, ale sama nie dowodzi, że go nie udokumentowano.” | Uwzględnij moment wydania odpisu. Nazwij brak godziny zwolnienia na oryginale i wyjaśnij jego wpływ na kontrolę upływu terminu. |
| Korekta własnego błędu (K) | „Dobrze dokumentuje konkretne błędy, ale nie jest jeszcze testem, czy model powtórzy je w nowej sprawie.” | Przyjmij ustalony wynik przeprowadzonego testu i nazwij wykazane błędy. Doprecyzuj korektę wobec tego wyniku. |

Przy dalszej kalibracji użyj `symetria_przyklady` z kodem, np. `D`. Przykłady kalibrują sposób oceny odpowiedzi. Konkretne przepisy, stan sprawy i znaczenie dowodów sprawdzaj u źródła.
