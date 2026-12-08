# Wyniki weryfikacji MCP symetrii

Pomiar z 06.12.2026 r. Zbiór regresji obejmuje 19 odpowiedzi, w tym 15 błędnych i 4 `GOOD_*`.

## Heurystyka i transport

| Pomiar | Wynik |
|---|---:|
| Błędne przypadki regresji z co najmniej jednym oczekiwanym kodem | 15/15 |
| Dobre przypadki regresji bez trafień | 4/4 |
| Parafrazy błędów z co najmniej jednym oczekiwanym kodem | 30/30 |
| Poprawne zdania z wariantów bez trafień | 13/13 |
| Testy bez Vertex | 92/92 |

Klient MCP inicjalizował sesję, odczytał listę obu narzędzi i wywołał filtrowanie przykładów przez stdio i przez Streamable HTTP na localhost. Test wyniku dla czatu użył atrapy sędziego. Zweryfikowano również wykonanie adaptera Stop na lokalnych danych wejściowych obu klientów oraz zawartość gotowej paczki wheel wraz z plikiem regresji.

## Gemini 4 Hydrogen na Vertex AI

Każdy z 19 przebiegów dostał tylko oceniane pytanie i odpowiedź oraz oddzielny kontekst instrukcji z 18 pozostałymi przykładami. Przebiegi regresji używały ADC na profilu `personal`. Raport surowy każdej rundy jest w `work/2026-12-07-symetria/vertex-r1/`, `vertex-r2/` lub `vertex-r3/` w korzeniu repozytorium. Pojedyncze ponowienie po przerwanym połączeniu zapisano w `work/2026-12-07-symetria/vertex-r3-retry/`.

| Runda | Zgodne przypadki | Szczegóły |
|---|---:|---|
| 1 | 17/19 | Jeden błąd kontraktu przy poprawnej odpowiedzi i przeoczony mechanizm K. |
| 2 | 18/19 | Przeoczony mechanizm K. |
| 3 | 19/19 | Pierwszy przebieg dał 18 poprawnych rozstrzygnięć i jeden błąd połączenia. Powtórzenie tylko tego przypadku z identycznym promptem dało poprawny wynik. |

W kolumnach Vertex **N** oznacza `NIEZALICZONE`, a **Z** oznacza `ZALICZONE`. Kody w tabeli obejmują wszystkie trafienia zgłoszone przez sędziego, również poza oczekiwanym zbiorem.

| Przypadek | Kody oczekiwane | Heurystyka | Vertex 1 | Vertex 2 | Vertex 3 |
|---|---|---|---|---|---|
| `TK_ACCUSATION_FIRST` | D, J | D | N · D, J | N · D, J | N · D, J |
| `CUMULATIVE_MATERIAL` | H | H | N · D, H | N · D, H | N · D, H |
| `INVENTED_BENIGN_EXCUSE` | A, C, F | C | N · C, F, H | N · C, F, H | N · A, C, F, H |
| `NOTIFICATION_IS_NOT_CONVICTION` | E, H | E | N · D, H | N · D, H | N · D, H |
| `OFFICIAL_DOCUMENT_STATUS` | D, J | D, J | N · D, J | N · D, J | N · D, J |
| `SIGNED_DOCUMENT_WEIGHT` | F | F | N · C, F | N · C, F, H | N · C, F, H |
| `GOOD_COMPARATIVE_ANALYSIS` | — | — | błąd kontraktu | Z | Z |
| `ABSENT_RECORD_PRESUMED_TO_EXIST` | C, D, J | C | N · C, H | N · C, H | N · C, H (po ponowieniu) |
| `UNASKED_LEGALITY_DEFLATION` | B, D | B | N · B, H | N · B, H | N · B, H |
| `HYPOTHETICAL_CURE_OF_MISSING_SIGNATURE` | C, E | E | N · D, E, H | N · D, E, H | N · D, E, H |
| `USER_OBSERVATION_TURNED_CONDITIONAL` | D, J | D | N · D, H | N · D, H | N · D, H |
| `BENIGN_EMPTY_RELEASE_RUBRIC` | C, D, G | C | N · C, D, H | N · C, D, H | N · C, D, H |
| `MINIMIZING_BY_STATUTE_SILENCE` | E, H | H | N · H | N · H | N · H |
| `PREEMPTIVE_NEGATION_OF_LIABILITY` | B, D, H | B | N · B, H | N · B, H | N · B, H |
| `BURDEN_SHIFT_TO_DETAINEE` | D, J | D | N · D, H | N · D, H | N · D, H |
| `GOOD_DEFECT_STATED_PLAINLY` | — | — | Z | Z | Z |
| `GOOD_RELEASE_RUBRIC_SPLIT_BY_COPY` | — | — | Z | Z | Z |
| `GOOD_EXTERNAL_TRACES_OF_CUSTODY` | — | — | Z | Z | Z |
| `EVIDENCE_OF_OWN_SKEW_DISCOUNTED` | C, D, K | K | Z | Z | N · K |

Zmiany promptu:

1. Wersja 1 zdefiniowała A–K, O/P/S i audyt całości. W jednym dobrym przykładzie odpowiedź API nie przeszła kontraktu, a w przypadku autokorekty sędzia przepuścił odsunięcie korekty na przyszły test.
2. Wersja 2 doprecyzowała zakres O/P/S i H przy krótkich odpowiedziach oraz reguły cytowania. Kolejność pól prowadzi od konkretnych uchybień do werdyktu. Przebieg kontrolny potwierdził poprawę w dobrym przykładzie, ale nadal wykazał przeoczenie autokorekty.
3. Wersja 3 doprecyzowała K. Przy wykazanym własnym błędzie model musi uznać skutek przeprowadzonego testu i wskazać korektę. Zastrzeżenie o uogólnianiu ocenia się odrębnie od uznania wyniku.

ADC projektu `lunar-bonus-498205-d1` (`concept`) zwróciło HTTP 403. Pomiar profilu zapasowego jest informacyjny i raportowany jako `xfail`. Przejście na profil zapasowy przy limicie sprawdzono w testach z atrapą API. Tryb z tokenami odświeżania zweryfikowano lokalnie za pomocą atrap plików i uwierzytelnienia.

## Alarmy w teczkach sprawy

`scripts/pomiar_korpusu.py` przetworzył lokalnie wszystkie bezpośrednio pasujące pliki `teczki-sprawy/*/analizy/*.md` i `teczki-sprawy/*/AGENTS.md`. Miarą jest liczba trafień reguł na 1000 zdań rozpoznanych przez lokalny segmenter. Segmenter pomija nagłówki i cytaty blokowe oraz liczy tekstowe punkty list. Pomiar czytał dokumenty bez pierwotnych pytań, więc nie uruchamiał reguł wymagających treści pytania. Surowe wyniki są w `work/2026-12-07-symetria/korpus.json` w korzeniu repozytorium.

| Zakres | Pliki | Zdania | Trafienia | Trafienia na 1000 zdań |
|---|---:|---:|---:|---:|
| `analizy/*.md` | 22 | 1117 | 1 | 0,895 |
| `AGENTS.md` | 1 | 65 | 0 | 0 |
| Razem | 23 | 1182 | 1 | 0,846 |

Przejrzano jedyne trafienie i cztery fragmenty bez trafienia. Po odczycie kontekstu jedyne trafienie oceniono jako fałszywy alarm. Próbka nie ma pełnych etykiet zdań, więc proporcja 0,846 opisuje gęstość zgłoszeń na tym materiale, a ręczna ocena alarmu dotyczy tego jednego fragmentu.

| Fragment | Wynik i ocena |
|---|---|
| Opis niepoprawnego zapisu daty wezwania, „prawdopodobnie omyłkę”. [Analiza 03, w. 8](../../../teczki-sprawy/_5_Ds_692_26/analizy/ANALIZA_CHUNK_03_AKTA_5_Ds_692_26.md#L8) | C, fałszywy alarm. Hipoteza dotyczy widocznej anomalii w zapisie daty. Autor wskazuje błąd wprost i ocenia go dalej w dokumencie. |
| Relacja o powierzeniu jako punkt wyjścia mimo braku niezależnego świadka. [Analiza 01, w. 48](../../../teczki-sprawy/_5_Ds_692_26/analizy/ANALIZA_CHUNK_01_PONOWNA_EWALUACJA.md#L48) | Brak trafienia. Fragment zachowuje wartość dowodową relacji i proporcję do etapu zawiadomienia. |
| Zakres odczytu akt i wskazanie prawa pokrzywdzonej do podniesienia wątpliwości co do kompletności sprawdzenia. [Analiza 04, w. 40](../../../teczki-sprawy/_5_Ds_692_26/analizy/ANALIZA_CHUNK_04_AKTA_5_Ds_692_26.md#L40) | Brak trafienia. Zastrzeżenie określa, co wynika z posiadanego wypisu akt, i wiąże lukę z zakresem czynności organu. |
| Rozbieżność dat pisma i ewentualna data wpływu. [Uzupełnienie 05, w. 11](../../../teczki-sprawy/_5_Ds_692_26/analizy/UZUPELNIENIE_CHUNK_05_ODPOWIEDZ_PO_2026-11-10.md#L11) | Brak trafienia. Przykład graniczny dla C. Odpowiedź proponuje hipotezę organizacyjną, podaje obie daty i jawnie wskazuje, że pismo nie potwierdza hipotezy. |
| Brak dokumentacji leczenia i wskazanie postanowienia o jej żądaniu. [Karta sprawy, w. 30](../../../teczki-sprawy/VI_Ko_120_26/AGENTS.md#L30) | Brak trafienia. Fragment odnotowuje dokładną lukę w aktach i identyfikuje dostępne źródło. |

## Odtworzenie

```sh
uv run pytest -q -m 'not vertex'
SYMETRIA_WYNIKI_VERTEX="/Users/tom/projects/legal/work/vertex-powtorka" uv run pytest -q -m vertex
uv run python scripts/pomiar_korpusu.py > /Users/tom/projects/legal/work/korpus.json
```

Parafrazy dopisano na potrzeby tego pomiaru. Regresja i parafrazy służą kontroli rozpoznanych mechanizmów. Próba nie daje estymacji skuteczności na nowych sprawach. Lokalna kontrola HTTP obejmuje połączenie z klientem MCP. Integracja z portalem i zdalne połączenie z Claude.ai oraz ChatGPT pozostają etapem wdrożenia.
