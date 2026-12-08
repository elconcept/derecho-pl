---
name: adeu-docx
description: Edycja pism w .docx z natywnymi Word Track Changes - bez niszczenia formatowania OOXML. Czyta .docx do Markdown (CriticMarkup) dla LLM, aplikuje zmiany jako sledzone (w:ins/w:del) + komentarze. Silnik = adeu. Używasz zawsze do edycji `.docx`.
---

# Adeu DOCX po polsku

Wrapper nad **adeu** - dwukierunkowy konwerter miedzy `.docx`
a Markdown (CriticMarkup), z aplikacja zmian z powrotem do `.docx`. Robi to,
czego `python-docx` NIE potrafi: wstrzykuje **natywne Word Track Changes**
(`w:ins`/`w:del`) i komentarze, zachowujac formatowanie, fonty i marginesy.

## Wymagania

`uv` (jezeli brak: `pip install uv`). adeu pobiera sie samo przy pierwszym uzyciu.

## Workflow (5 krokow)

### 1. Czytaj - .docx do Markdown dla LLM

```bash
uvx --prerelease=allow adeu extract umowa.docx --page all -o umowa.md
```

Zwraca czysty Markdown (+ opcjonalny Semantic Appendix: defined terms, cross-references,
typos). LLM pracuje na semantyce, nie na surowym OOXML - kilkukrotnie mniej tokenow
niz wrzucenie pliku w postaci binarnej.

### 2. Przygotuj liste zmian - edits.json

Format to lista obiektow `modify` (search-and-replace na tekscie, NIE na pozycji):

```json
[
  {
    "type": "modify",
    "target_text": "sad wlasciwy dla siedziby Zleceniodawcy",
    "new_text": "Sad Arbitrazowy przy KIG w Warszawie",
    "comment": "Proponuje arbitraz zamiast sadu powszechnego."
  }
]
```

`target_text` musi byc jednoznaczny - adeu blokuje niejednoznaczne dopasowania
ZANIM dotkna pliku (bramka walidacji). Jezeli fragment wystepuje kilka razy,
doprecyzuj kontekst.

### 3. Aplikuj - natywne Track Changes

```bash
uvx --prerelease=allow adeu apply umowa.docx edits.json -o umowa_redline.docx --author "Kancelaria"
```

Daje `umowa_redline.docx` ze sledzonymi zmianami i komentarzami. Bez `--author`
adeu wpisuje nazwe konta systemowego biezacego uzytkownika - **zawsze podawaj
`--author` jawnie**, zeby nie wyciekla nazwa konta do dokumentu.

**Zweryfikuj strukture niezaleznie od komunikatu narzedzia** - exit 0 i "applied"
przy kazdej pozycji nie dowodza, ze Word pokaze zmiany jako sledzone:

```bash
python -c "
import zipfile,re
x=zipfile.ZipFile('umowa_redline.docx').read('word/document.xml').decode('utf-8')
print('w:ins',len(re.findall(r'<w:ins ',x)),'| w:del',len(re.findall(r'<w:del ',x)),'| w:delText',len(re.findall(r'<w:delText',x)))
"
```

Usuniety tekst musi siedziec w `w:delText`, nie w `w:t`. Zero `w:ins` przy
"applied" w logu = zmiany poszly poza mechanizm track changes (tak zachowywal sie
drugi silnik, patrz sekcja o genoffice nizej).

### 3a. Skan placeholderow - bramka "czy draft nie wychodzi z dziurami"

```bash
# sciezka scripts/ wzgledem katalogu tego skilla, jak w kroku 2a
python scripts/skan_placeholder.py umowa_redline.docx        # tez .md / .txt, wiele plikow naraz
python scripts/skan_placeholder.py umowa_redline.docx --json # raport maszynowy
```

Wykrywa niedokonczone pola: `[...]`, `[   ]`, `[wstaw ...]`, `[insert ...]`,
`TBD`, `DO UZUPELNIENIA`, `$X` / `$___`, ciagi podkreslen `___`, placeholder
sygnatury `NN/RR`, puste pola dat (`dnia __`, `[data]`) i kwot (`[kwota]` oraz
kazde `0,00 zl` - czesty artefakt niewypelnionego pola; jezeli kwota zerowa
jest zamierzona, odnotuj to przy przekazaniu). Raport `plik:pozycja` (paragraf w .docx,
linia w tekscie) + fragment kontekstu.

Zero zaleznosci (Python stdlib, .docx czytany przez `zipfile`). Exit 0 = czysto,
exit 1 = znaleziska. **Kazde znalezisko blokuje wysylke** - uzupelnij pole.

## Pozostale komendy

```bash
uvx --prerelease=allow adeu diff v1.docx v2.docx          # wizualny diff dwoch wersji
uvx --prerelease=allow adeu apply --live edits.json       # edycja zywego dokumentu w Word (Windows + MS Word)
```

## Ograniczenia

- `target_text` na dopasowaniu tekstu - przy duplikatach trzeba kontekstu.
- Silnik zewnetrzny (adeu, Dealfluence) - przy kazdej zmianie wersji uruchom
  `python scripts/smoke_adeu.py --wersja X.Y.Z` (dluga syntetyczna umowa, zmiana w ostatnim
  paragrafie, kod 0 = OK, 10 = UWAGI, czyli znane ograniczenia wersji, 20 = BLOKADA).
  Kontrola pozytywna: `--bez-page-all` wymusza `--page 1` i musi dac BLOKADE.
- W `vendor/docx-engine/` lezy DRUGI silnik (GenOffice, Apache-2.0), zweryfikowany
  pomiarowo, ale **NIE wpiety w zaden krok workflow**. Workflow stoi w calosci na adeu.
