# Architektura

- `core.py` dzieli polski tekst na zdania, pomija cytaty i bada współwystępowanie składników mechanizmu (np. brak wpisu + spekulacja o innym zapisie). Zwraca kod, fragment i wyjaśnienie. Wymaga wyłącznie standardowej biblioteki Pythona.
- `sedzia.py` wysyła trzy pola wejścia do świeżego wywołania Vertex AI. Schemat `responseSchema` powstaje z kontraktu Pydantic. Lokalna walidacja sprawdza typy, zgodność statusu z trafieniami i to, czy każdy wskazany fragment występuje w ocenianym tekście. Przy testach leave-one-out przykłady kalibracyjne są budowane z pominięciem ocenianego przypadku.
- `server.py` udostępnia dwa narzędzia przez MCP. Status merytoryczny pochodzi od sędziego, a heurystyka dostarcza oddzielne wskazówki. Licznik w stopce zlicza unikalne pary kodu i fragmentu po ujednoliceniu odstępów. Przy awarii Vertex wynik to `NIEZALICZONE` z opisem niedostępności oceny.
- `przyklady.py` ładuje kopię pliku regresji z danych pakietu. Test porównuje ją bajtowo z oryginałem, jeśli pakiet jest uruchamiany w repozytorium.

Serwer przekazuje do Google pytanie, projekt i przekazany materiał. Na bieżąco odsyła wynik przez MCP. Logi serwera nie zapisują treści wejścia, odpowiedzi dostawcy ani danych uwierzytelniających. Ocenę symetrii i weryfikację stanu prawnego wykonuje się odrębnie.

## Tryb czatu i dostęp

Założenia z [PYTANIA.md](PYTANIA.md) przewidują portal lex.xlap.pl oraz tokeny odświeżania na hoście bez przeglądarki. Backend nasłuchuje na loopback. Docelowy portal odpowiada za uwierzytelnienie klientów, HTTPS i przekazanie żądań Streamable HTTP do lokalnego `/mcp`, z nagłówkiem Host odpowiadającym lokalnemu backendowi. Dopóki portal nie udostępnia tej ścieżki, oba transporty można sprawdzić lokalnie.

## Hooki lokalne

Hooki korzystają ze wspólnej heurystyki `core.py`, tylko w lokalnym procesie. Nie wywołują Vertex AI, nie łączą się z MCP ani nie są dowodem weryfikacji prawnej. Nie odczytują plików zapisanych w toku tury. Nie wpisuj polecenia drugi raz w konfiguracji globalnej.

| Klient | Konfiguracja w projekcie | Rzeczywiste działanie |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/hooks#stop) | `.claude/settings.json` | `Stop`: zgłasza korektę przy trafieniu. |
| [Codex](https://learn.chatgpt.com/docs/hooks#stop) | `.codex/hooks.json` | `Stop`: korekta; użyj `/hooks` do zatwierdzenia aktualnej definicji, jeśli klient tego wymaga. |
| [Gemini CLI](https://geminicli.com/docs/hooks/reference/#afteragent) | `.gemini/settings.json` | `AfterAgent`: `deny` prosi o korektę; nie cofa tekstu wcześniej przesłanego strumieniem. |
| [Qwen Code](https://qwenlm.github.io/qwen-code-docs/en/users/features/hooks/#stop) | `.qwen/settings.json` | `Stop`: korekta; obowiązuje natywne zaufanie projektu. |
| [OpenCode](https://opencode.ai/docs/plugins/#discover) | `.opencode/plugins/symetria.js` | `session.idle`: obserwacja po odpowiedzi; interfejs TUI może pokazać ostrzeżenie. To nie jest blokada; w trybie headless nie ma stopki ani TUI. |
| [Windsurf Cascade](https://docs.windsurf.com/de/windsurf/cascade/hooks#post-cascade-response) | `.windsurf/hooks.json` | `post_cascade_response`: lokalna obserwacja po odpowiedzi, bez blokowania. Ostatni wynik bez treści rozmowy: `.archive/symetria/windsurf-last.json`. Wejście Cascade może zawierać streszczenia narzędzi, więc wynik jest orientacyjny. |

**Brak równoważnego adaptera:** [OpenHands](https://github.com/OpenHands/software-agent-sdk/blob/main/openhands-sdk/openhands/sdk/hooks/manager.py#L180-L199), [Kiro](https://kiro.dev/docs/hooks/types/#agent-stop) i [Devin Local](https://docs.devin.ai/cli/extensibility/hooks/lifecycle-hooks#stop) nie przekazują ostatniej odpowiedzi w udokumentowanym kontrakcie Stop. [Hermes](https://github.com/NousResearch/hermes-agent/blob/main/website/docs/user-guide/features/hooks.md#shell-hooks) wymaga ustawień profilu, a obserwator po odpowiedzi nie blokuje. Dla Grok, Qoder i Vibe nie potwierdzono lokalnego kontraktu zdarzenia z finalnym tekstem. Same katalogi `skills` nie świadczą o obsłudze hooków. Nie instalujemy udawanych wpisów.

Po zsynchronizowaniu `main` otwórz zaufaną sesję w repozytorium i przejrzyj ewentualne zgody klienta. Potrzebny jest Python 3; konfiguracje poleceń zakładają `python3`, a Codex i OpenCode mają wariant `py -3` dla Windows. Nie nadawaj zaufania w imieniu użytkownika. Jeśli klient ma już projektowy plik ustawień, scal rejestrację zamiast nadpisywać lokalne ustawienia.

Dla Stop pole `stop_hook_active` ogranicza kolejne zatrzymania w tej samej turze. Adapter pomija katalogi materiału (`dowody`, `oswiadczenia`, `akta`, `pisma`, `opracowania`, `_robocze`), jeśli klient poda ścieżkę w odpowiednim polu. Zależnie od klienta brak tekstu pomija ocenę lub uruchamia istniejący odczyt końca lokalnego transkryptu Stop. Obserwator raportuje wyłącznie status, liczbę i kody, nie zapisuje fragmentów odpowiedzi.

`hooks/instaluj.sh` to nadal generator starszego trybu Stop: nie jest potrzebny dla rejestracji projektowych z tabeli.

[Schemat odpowiedzi Vertex AI](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/capabilities/control-generated-output)
