# Pisma procesowe

Pięć niezależnych skilli w jednej wtyczce, bez serwerów MCP:

- [Humanizer](skills/humanizer/SKILL.md): Redakcja tekstu bez zmiany faktów.
- [Pozew cywilny](skills/pozew-cywilny/SKILL.md): Projekt pozwu i weryfikacja przesłanek.
- [Redline DOCX](skills/redline-docx/SKILL.md): Śledzone zmiany i kontrola dokumentu.
- [Subsumpcja](skills/subsumpcja/SKILL.md): Norma, fakty, wniosek i słabe ogniwa.
- [Zażalenie na postanowienie prokuratora](skills/zazalenie-na-postanowienie-prokuratora/SKILL.md): Projekt zażalenia i dobór scenariusza.

Wywołuj skill jawnie, np. `$subsumpcja`. Weryfikuj źródła prawne w urzędowych bazach, jeżeli nie masz odpowiedniego konektora. Warstwa plikowa redline wymaga narzędzia obsługującego natywne Word Track Changes; bez niego otrzymasz listę proponowanych zmian, nie zmodyfikowany DOCX.
