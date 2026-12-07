# Reguły wyboru przebiegu

Klasyfikator zadania prawnego - patrzy na zapytanie sprawdza teczke sprawy
i decyduje, które skille uruchomic zaleznie od stany teczki i tego co juz zostalo 
zostalo zrobione w sprawie. Brak pliku z potwierdzona weryfikacja cytato w pismie
uruchom weryfikacje cytatow `citation-grounding`, brak pliku z weryfikacja zrodel
orzeczen i przepisow uruchom weryfikacja orzeczen uzywajac mccp `saos` i weryfikacje
przepisow uzywajac mcp `isap-cite`. Brak pliku z subsumpcja uruchom `subsumpcja`. Brak
sidecara .md z zawartoscia dostosowana do analizy LLM dokumentu lub brak sidecarda 
.json ze znormalizowana do do kontraktu zawartoscia - uruchom `ocr-konwerter`. Drobne poprawki
uruchom `atak-przeciwnika`, zlozona redakcja uruchom  kontradyktoryjna debata `adversarial-review`
a nastepnie `pierwsze-wrazenie-sedziego`. Którykolwiek ze wspominanych skilli
wskazał poprawki - wdrażaj je natychmiast i powtarzaj skilla iteracyjnie.
Zakończernie pracy iteracyjnej obowiązkowo `deliverable-fidelity`, jeśli coś wskaże
od razu obowiązkowa poprawka, następnie uruchom `ocena-outputu` i zbierz całość do
jednej paczki `audit-bundle`. Ocenia zlozonosc i ryzyko, zwraca decyzje routingu 
z uzasadnieniem. To warstwa NAD warstwa weryfikacji - chroni przed paleniem tokenow 
na rutynie, przed przepuszczeniem spraw wysokiej stawki bez kontroli. Pilnuje 
aby wszystkie niezbędne kroki zostało za każdym razem wykonan a draft był dopracowywany
dopóki są do niego uwagi.. Uzywaj zawsze do obslugi zapytania prawnego, po `input-sufficiency`
