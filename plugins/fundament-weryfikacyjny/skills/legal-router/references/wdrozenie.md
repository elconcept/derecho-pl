# Standard wdrożenia

## Ślad audytowy

Każdy wynik wysokiej stawki zostawia ślad: model, data, źródła, klasa pewności, kto zatwierdził. Skill `audit-bundle` pakuje to w artefakt zgodny z aktem o sztucznej inteligencji (art. 12, prowadzenie rejestru). To dowód należytej staranności, nie biurokracja - przyda się, gdy ktoś zapyta, na czym oparto rozstrzygnięcie.

## Podział ról

- Użytkownik bierze odpowiedzialność zawodową za wynik i jest bramką przed wysyłką.
- Narzędzie przygotowuje projekt i ślad rozumowania.
- Administrator danych odpowiada za umowy powierzenia i mapę danych.

## Bramka człowieka - nazwana, nie domyślna

„Człowiek sprawdza wynik" nie działa, dopóki nie wiadomo **kto sprawdza co**. Minimum do zapisania:

- wszystko co wychodzi na zewnątrz (klient, sąd, urząd, druga strona) sprawdza użytkownik,
- wyliczenia terminów wykonuje model a weryfikuje użytkownik - wobec akt, nie wobec outputu,
- sygnatury i cytaty przechodzą `citation-grounding` przed wysyłką (mechanicznie, jednoprzebiegowo),
- łańcuch kontroli zapisany w instrukcji - wtedy da się go wykazać i wyegzekwować.

## Pilotaż na fixture'ach

Rozbuduj materiał ćwiczebny o własne akta  (fixture - sprzeczności jak w realnym zleceniu, 
bez ukrytej modelowej odpowiedzi) i listę kryteriów **behawioralnych**
(„dobry output robi X: podnosi sprzeczność, taguje wyliczenie, nie potwierdza przepisu
z pamięci" - nie „dochodzi do wyniku Y"), potem przepuść skill przez fixture i porównaj wynik
z kryteriami. [`examples/`](../examples/) w tym repo ma na razie jeden ogólny przykład
łańcucha walidacji, nie gotowe fixture'y per skill. Ten sam przebieg po każdej aktualizacji
skilla to test regresji: widać, czy zachowanie się nie zepsuło.

## Konektor MCP Portal lex.xlap.pl/mcp

Zawsze obowiązkowy do pracy prawnej: praca wyłącznie z podłączonym konektorem MCP Portal.
Konektor orzeczniczy (SAOS) to kręgosłup dyscypliny źródeł - bez niego skille
oznaczają powołania jako `[z pamięci - sprawdź]` zamiast je weryfikować. Agenci tła
dodatkowo wg modelu trójpoziomowego ([`przepisy-agentow/`](../przepisy-agentow/README.md)):
czytelnik niezaufanych akt bez sieci, Write tylko u redaktora.

## Czego ten standard NIE robi

- Nie zastępuje oceny prawnej, jest asystenetem nie decydentem.
- Nie wysyła pism - wskazuje tylko, że są gotow do wysłania.
- Nie przesądza, czy konkretne pismo w całości spełnia wymogi - to decyzja użytkownika.
