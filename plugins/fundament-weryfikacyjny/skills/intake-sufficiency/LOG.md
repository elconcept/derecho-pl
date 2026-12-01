# LOG — intake-sufficiency

## 2026-11-28 — przyjęcie skilla do pluginu GPT

- Źródło: plik `SKILL.md` przekazany przez użytkownika w rozmowie; autor CONCEPT, wersja 0.9.1.
- Odczytano cały plik (156 linii, 7752 bajty), przejrzano frontmatter, opis wyzwalania, rubrykę, workflow, przykłady JSON/Markdown, reguły twarde, sekcje o AI Act i granice pluginu.
- Decyzja: **zero zmian w `SKILL.md`**, także w metadanych, pisowni, formatowaniu i numeracji. Zachowano plik bajt w bajt; SHA-256 oryginału i kopii: `c046641c5594d91d67e58b118f20fa8c79a923f71c5c61ecfb76fe6871010a10`. Git blob: `385faf51803c90b7d9886c4d3714865a43c7037e`.
- Uzasadnienie: skill ma przenośny, instrukcyjny charakter; brak skryptów, odwołań do mechanizmów Gemini lub wymaganych konektorów. Zmiana logiki, wag, progów lub schematu bez uzgodnienia byłaby nieuzasadniona.
- Dodano `agents/openai.yaml`: polska etykieta, krótki opis, przykładowy prompt i `policy.products: [CHAT]`, `allow_implicit_invocation: true`. Jest to adaptacja techniczna do produktu ChatGPT, bez ingerencji w instrukcje.
- Zidentyfikowano konwencję repo `elconcept/derecho-pl`: plugin pod `plugins/<slug>`, przenośny manifest `plugin.json`, zgodny manifest `.codex-plugin/plugin.json`, rejestr `.agents/plugins/marketplace.json`. Utworzono nową jednostkę `fundament-weryfikacyjny` (nazwa wyświetlana „Fundament weryfikacyjny”, doprecyzowana na podstawie tekstu skilla; wersja początkowa pluginu 0.1.0, odrębna od wersji skilla 0.9.1). Kategoria Legal. Zarejestrowanie w marketplace i aktualizacja README są czynnościami repozytoryjnymi, nie zmianami skilla.
- Nie dodano MCP, aplikacji, hooków, skryptów ani dodatkowych skilli. Odwołania do źródeł i skilli towarzyszących pozostają w oryginale; ich dostępność nie jest gwarantowana przez plugin.
- Dodano trzy proste kwadratowe SVG do prezentacji pluginu (tarcza z potwierdzeniem), w manifestach wskazano logo i ikonę. Nie zmieniono wizerunku istniejących pluginów.
- Sprawdzono aktualne wskazówki OpenAI: https://developers.openai.com/plugins/build/plugins oraz https://developers.openai.com/plugins/build/skills ; zastosowano format przenośny Agent Plugins 1.0 i zgodny manifest kompatybilności.

### Obserwacje redakcyjne (bez zmian)

1. Rubryka określa wagi i progi (sumują się do 100), ale nie definiuje zasad naliczania części punktów w ramach wymiaru ani osobnej bramki dla braków krytycznych mimo wyniku >= 50. Do rozważenia w kolejnej wersji dla powtarzalności.
2. Przykład pytań używa wymiarów `podmiot` i `ograniczenia`, których nie wymienia sześciowymiarowa rubryka. Schemat JSON nie zawiera punktów/uzasadnienia per wymiar, mimo wymogu workflow. Kolejność workflow przeskakuje z 4 na 6. Opis używa `legal-request-router-pl`, a metadata i treść `legal-request-router`. Zachowano bez harmonizacji.
3. Neutralność jurysdykcyjna dotyczy metody; przykładowe źródła i skróty są polskie. Weryfikacja w źródłach jest warunkiem, ale samo wymienienie SAOS/ISAP nie zapewnia dostępu. Nie zmieniono instrukcji; nie deklarowano działającej integracji.
4. Wzmianka o art. 14 AI Act i odpowiedzialności za błędy nie została zweryfikowana merytorycznie w ramach adaptacji technicznej; nie jest to certyfikat zgodności prawnej.
5. Bramka zatrzymania analizy oraz nadzór człowieka są zasadami metody. Nie stanowią technicznego wymuszenia przez host ani gwarancji automatycznego wywołania w każdym zadaniu.

### Walidacja wykonana

- Porównanie bajtowe z oryginałem i SHA-256: PASS.
- Parsowanie frontmatter YAML, nazwa katalogu = nazwa skilla, niepuste instrukcje, wersja 0.9.1: PASS.
- Kontrola sumy wag rubryki (100), długości metadanych i promptów, polityki CHAT, ścieżek ikon i poprawności kwadratowych SVG oraz braku MCP/aplikacji: PASS.
- Pełny test behawioralny w oddzielnej sesji ChatGPT i uruchomienie pełnego walidatora autopilota nie zostały wykonane na tym etapie. Kontrole statyczne nie dowodzą jakości działania modelu ani zgodności z AI Act.
- Uruchomiono `quick_validate.py` ze skilla skill-creator: PASS. Sprawdzono zgodność obydwu manifestów, układ katalogów i brak symlinków: PASS.

## 2026-11-30 - audyt i korekta kontraktu (skill 0.9.1 -> 0.9.2, plugin 0.1.0 -> 0.1.1)

### Zakres i stan źródłowy
- Plugin Creator: `Plugin_220ce22b5a788191a9b9502113b385a5`, release `pluginrel_6b0ad5ee0fa881918aee9b978aa4ddec`, WORKSPACE/PRIVATE. Inwentaryzacja i historia wydań pokazały tylko jeden skill: `intake-sufficiency`. Zgłoszony drugi skill nie jest widoczny; nie utworzono jego fikcyjnego LOG ani nie dokonano nieautoryzowanego doboru skilla. Repozytorium i ścieżka manifestu wskazane w poprzednim wpisie nie zwróciły pliku (404). Próba pobrania archiwum zakończyła się błędem rozwiązywania hosta; pliki tekstowe odczytano z Plugin Creator. Poprzedni LOG zachowano znak w znak (4086 znaków, 4208 bajtów przed dopisaniem; kontrola FNV-1a 68077ab3). Oryginalny SHA-256 SKILL.md powyżej pochodzi z poprzedniego wpisu; nie przeliczono go z archiwum.
- Standard: https://agentskills.io/specification (name 1-64, description 1-1024, opcjonalne metadata jako mapa string/string, zalecenie <500 linii i <5000 tokenów); https://developers.openai.com/plugins/build/skills. Cel projektowy użytkownika: <=5000 znaków, niezależnie od oficjalnego zalecenia tokenowego. Nie mylić znaków z bajtami ani tokenami.
- Oryginał: 7680 znaków, 7752 bajty, 156 linii; description 506 znaków z końcowym LF. Frontmatter miał name/description/metadata; YAML poprawny, metadata dozwolone w Agent Skills, ale zbędne do wyzwalania. Wersja i autor zachowane w historii, nie zmieniono autorstwa. Długość description była poprawna, treść wymagała doprecyzowania.

### Dokładne zmiany
1. `SKILL.md`, frontmatter: zachowano `name: intake-sufficiency`; przepisano description poprawnym językiem polskim, wskazano konkretne zadania (akta, opinia, audyt, pismo procesowe, umowa, negocjacje), wejście, rezultat (punktacja, decyzja, karta) i negatywne wyzwalacze (definicja ogólna, gotowy wynik, niezmienione zweryfikowane wejście). Usunięto mylącą nazwę `legal-request-router-pl` z opisu. `metadata` (author CONCEPT, version 0.9.1, companion_skills: legal-request-router, citation-grounding-pl) przeniesiono do LOG jako historyczne informacje; nie deklaruje się niezainstalowanych zależności. Wersja wewnętrzna korekty 0.9.2 jest rejestrowana w LOG.
2. Zakres: zamiast rozbudowanej filozofii krótki kontrakt; wyraźne rozróżnienie faktu podanego, udokumentowanego, rozbieżności i premisy prawnej; wykorzystanie już dostępnych danych. Usunięto nieudokumentowane twierdzenie ilościowe o połowie złych opinii.
3. Rubryka: zachowano 6 wymiarów, wszystkie wagi (10/20/20/20/20/10) i progi 50/80. Wprowadzono stałe ID `cel`, `summary`, `analizy`, `fakty`, `stanowisko`, `kryteria_sukcesu`; podmiot, jurysdykcja, zakres i terminy w summary, ograniczenia w stanowisko. Zdefiniowano mnożnik 0/0,5/1, podstawę oceny i jawnie uzasadnione nie_dotyczy. Nie wymaga się gotowej analizy, gdy jej wykonanie jest celem. Zmiana ma zwiększyć powtarzalność bez zmiany wag.
4. Bramka: oddzielono `werdykt` od `decyzja` STOP/WARUNKOWO/GO. Brak krytyczny, istotna niewyjaśniona sprzeczność lub niezweryfikowana/obalona nieskorygowana istotna premisa blokuje niezależnie od wyniku. Przy brakach niekrytycznych jawny zakres warunkowy. Dotychczasowy STOP dla insufficient zachowany. Naprawiono przypadek strong mimo braku celu lub daty doręczenia.
5. Workflow: naprawiono numerację 1-6, ustalono kolejność rubryka -> premisy -> weryfikacja -> bramka/pytania -> karta -> przekazanie. Weryfikacja premisy wyłącznie z odczytanego adekwatnego źródła, z wersją/datą i identyfikatorem. Przy braku źródła nie deklaruj weryfikacji i STOP zależnej analizy. Przy obaleniu skoryguj podstawę. Nie dubluj pytań, przypisuj je do ID rubryki. Przy nowej informacji przelicz zmienione wymiary i bramkę. Intake poprzedza pracę, router dobiera kontrolę wyniku, nie zakłada się faktycznej dostępności towarzyszących skilli. Nie wykonano integracji z nieobecnym drugim skillem.
6. `references/kontrakt.md` (nowy): wydzielono pełny przykład JSON, czytelny format dla człowieka i szczegóły pięciu warstw ochrony. Zachowano nazwy pierwotnych głównych kluczy; dodano `wymiary`, `decyzja`, `blokady`, `nastepny_krok` do wystarczalnosc oraz `jurysdykcja` w karcie. Poprawiono niezgodne ID wymiarów i punkty w przykładzie, zapisano statusy i reguły źródłowe. Nowe klucze mogą wymagać aktualizacji ścisłego konsumenta; brak możliwości testu jego kompatybilności. Nie powielać JSON i Markdown bez potrzeby. Referencja ładowana dla formatu maszynowego lub w razie potrzeby szczegółów.
7. Ochrona: zachowano bramkę człowieka, zakaz fabrykowania źródeł i tagowanie pewności; usunięto bezwarunkowe przypisanie zgodności z art. 14 AI Act i twierdzenie o winie skilla. W referencji wyjaśniono, że wymagania prawne wymagają odrębnej oceny, a disclaimer nie zastępuje kontroli. Neutralność jurysdykcyjna dotyczy metody, źródła zależą od hosta. Nie dodano MCP, skryptów runtime ani zależności.
8. `references/evals.json` (nowy): 14 przypadków deterministycznych z wektorami ocen, flagami, oczekiwaniami i faktycznymi wynikami; 8 przejść scenariuszowych w bieżącej sesji z promptem, oczekiwaniem i odpowiedzią kontrolną. Dane syntetyczne. Nie są to niezależne wywołania modeli ani test automatycznej selekcji hosta.
9. `agents/openai.yaml`, trzy SVG: bez zmian. Oba manifesty: wyłącznie bump 0.1.0 -> 0.1.1; identyczne defaultPrompt (typ, kolejność, treść), identyfikacja, prezentacja i deklaracje. Bez usuwania plików. Stary LOG zachowany w całości; niniejszy wpis dopisany.

### Wyniki

- SKILL.md po korekcie: 4864 znaków, 5040 bajtów, 47 linii; description 568 znaków. SHA-256: `3dd3fc09bc4e5a1c06d8e1f508e922dec6c82882da699b9da6ed35ecf415b1ff`.
- Deterministyczna walidacja punktacji i bramki 14/14 PASS. Testy E02/E03/E04/E05/E12/E14 wymuszają STOP pomimo adequate/strong; E08/E09/E10 testują granice; E06 testuje korektę podstawy, E11 nie_dotyczy, E13 brak blokowania przez nieistotną premisę. Skrypt testowy uruchomiony w sandboxie, nie dołączony do skilla. Dane wejściowe i klasyfikację ocen/flag przypisano ręcznie; test nie mierzy klasyfikacji przez LLM.
- Przejścia scenariuszowe M01-M08: 8/8 zgodne z kontraktem w recenzji manualnej bieżącej sesji, z czego 3 negatywne przypadki wyzwalania/ponownego wyzwalania. Nie jest to benchmark niezależnego modelu. Rzeczywiste wywołanie w osobnych sesjach, selekcja automatyczna hosta, integracja z drugim skillem i rygorystycznym zewnętrznym konsumentem JSON pozostają nieprzetestowane.
- Parsowanie YAML/JSON, równość nazwy skilla i katalogu, limit opisu, limit SKILL.md, suma wag, struktura i punkty przykładu JSON, poprawne ID wymiarów, UI policy CHAT, spójność manifestów i kwadratowe SVG: PASS. `quick_validate.py`: PASS. Dodatkowa walidacja lokalna i testy kontraktu; pełnego niezależnego runnera LLM ani walidatora Autopilot nie uruchomiono.
- Stan zapisu: przygotowana korekta do istniejącego pluginu z zabezpieczeniem expected_release_id; faktyczny wynik aktualizacji i odczytu po zapisie należy potwierdzić w raporcie operacji. Drugi skill nadal niedostępny w odczycie, brak DoD dla pary.

## 2026-11-30 — zachowanie oryginału SKILL.md (plugin 0.1.2)

- Na polecenie użytkownika dodano `SKILL.md.bak` obok aktywnego `SKILL.md`.
- Źródło: oryginalne archiwum `intake-sufficiency.zip` przesłane przez użytkownika 2026-11-28, plik `intake-sufficiency/SKILL.md`.
- Kopia bajt w bajt: 7752 bajtów, SHA-256 `c046641c5594d91d67e58b118f20fa8c79a923f71c5c61ecfb76fe6871010a10`. Zgodność z sumą odnotowaną przy przyjęciu skilla 2026-11-28: PASS.
- Bez zmian w aktywnym `SKILL.md`, instrukcjach i testach. Zwiększono wersję pluginu z 0.1.1 do 0.1.2 w obu manifestach.

## 2026-11-30 — przywrócenie oryginału na polecenie autora (plugin 0.1.3)

- Przywrócono `SKILL.md` z oryginalnego archiwum użytkownika `intake-sufficiency.zip` i potwierdzono identyczność bajtową z `SKILL.md.bak`: 7752 bajty, SHA-256 `c046641c5594d91d67e58b118f20fa8c79a923f71c5c61ecfb76fe6871010a10`. Przywrócono także oryginalne metadata, mimo akceptacji ich usunięcia przez autora, ponieważ końcowe polecenie dotyczyło pełnego powrotu do jego wersji.
- Wycofano całość zmian instrukcji z 0.1.1 oraz dodane wtedy pliki `references/kontrakt.md` i `references/evals.json`. Ich historyczna treść pozostaje w wydaniach 0.1.1 i 0.1.2; nie należy traktować ich testów jako walidacji oryginalnej metodologii. Zachowano backup oraz cały dotychczasowy LOG. Poza numerem wersji nie zmieniono manifestów ani pozostałych plików.

### Lekcja dla kolejnych audytów i redakcji skilli prawnych

- Priorytet intake-sufficiency: obowiązkowe wczytanie kontekstu przed każdą pracą prawną. Nie dodawać negatywnych triggerów ani wyjątków, które osłabiają tę intencję. Skill nie jest hookiem i nie zapewnia technicznej gwarancji; zachować argumentację wyjaśniającą modelowi reasoningowemu konsekwencje pominięcia skilla.
- Zachować nazwę skilla w nagłówku, jego filozofię, przykłady, twarde reguły i relacje z innymi skillami. Nie zastępować uzasadnień samymi rozkazami i nie inventować artefaktów ani kontraktów orkiestracji, których nie potwierdzono w rzeczywistym ekosystemie.
- Projekt jest przeznaczony do własnych polskich spraw autora, a nie do ogólnej obsługi kancelarii lub międzynarodowej jurysdykcji. Nie komplikować rubryki zbędnymi polami i identyfikatorami, które nie dają modelowi konkretnej operacji. Nie uzależniać oceny od arbitralnego uznania przez model, że dany kontekst nie jest potrzebny, jeśli to skill ma rozstrzygać o jego wystarczalności.
- Nie zmieniać skali 0-100, wag, kryteriów i architektury decyzji pod pozorem technicznego audytu. Audyt techniczny i propozycje zmian metodologicznych rozdzielać; przed wdrożeniem tych drugich przedstawiać pełny diff BYŁO/JEST z uzasadnieniem do decyzji autora. Limit długości nie upoważnia do utraty intencji, kontekstu ani siły instrukcji. Oryginał przywrócono w całości, bez wymuszania limitu 5000 znaków.
- Test przywrócenia: zgodność bajtowa z oryginalnym archiwum i backupem, zgodność SHA-256, zachowanie starego LOG i niezmienionych plików, manifesty zgodne. Test zachowania LLM nie jest częścią przywrócenia.

## 2026-12-01 — publikacja w elconcept/derecho-pl

- Źródło: wydanie Fundament weryfikacyjny 0.1.4. Przeniesiono skill z zasobami do marketplace GitHub. Nie zmieniono SKILL.md, skryptów ani metodologii. Zachowano historię i backupy. Publiczne manifesty pluginu zachowują nazwę autora; pominięto prywatny adres kontaktowy. Wspólny wzorzec organizacyjny znajduje się w references/format-pluginu-funkcyjnego.md.

## 2026-12-01 — CI / regresja

- Dodano automatyczną walidację frontmatter, nazwy katalogu, limitu description, wierszy i obecności LOG.md. Nie zmieniono SKILL.md ani rubryki. Walidacja strukturalna nie jest ewaluacją zachowania LLM. Wyniki wykonania CI są w GitHub Actions, a zakres w `references/ci-validation.md` w korzeniu repozytorium.
