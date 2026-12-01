## Pattern mechanicznego groundingu 

Zainspirowany AnttiHero/lavern (Apache 2.0, ADR-011).

## Guard STRONY

Wzorzec porównania nazw stron (Jaccard name-mismatch) zainspirowany funkcją
`_is_name_mismatch` z `john-walkoe/courtlistener_citations_mcp` (MIT, 2026). Zaadaptowano **ideę**
(parse → porównaj nazwy stron zadeklarowane vs rozwiązane → flaguj rozbieżność); kod, stop-lista
form prawnych PL/EU i progi napisane od zera. Logika walidacji reporterów US z tamtego repo NIE jest
przenoszona - żyje po stronie serwera CourtListener (wywołanie sieciowe + token), co łamie kontrakt
zero-cloud; z repo bierzemy tylko lokalną, jurysdykcyjnie-neutralną heurystykę nazw stron.

## Kontrakt generacyjny

Trójklasa znakowania przy generacji (Zweryfikowane / Do sprawdzenia /
Nie używać, tag przy linii, fail-closed dla klasy 3) - adaptacja „kolmiportainen varmuusmerkintä"
z `akunikkola/claude-for-legal-finland` (MIT, [references/viittaustyyli.md](https://github.com/akunikkola/claude-for-legal-finland/blob/main/references/viittaustyyli.md)). Stamtąd też lekcja dyscypliny placeholderów w przykładach (audyt siostrzanego projektu DE: ~58% złych sygnatur).

## Dyskonto języka szablonowego

Wzorzec `COMMON_LEGAL_PHRASES` z `AnttiHero/lavern`
(Apache 2.0, `src/mcp/tools/grounding-verifier.ts`) - trafiona fraza-wytrych liczy się 0.5 zamiast
1.0, żeby boilerplate nie zawyżał dowodu. Lista polskich fraz („z zastrzeżeniem", „w szczególności",
„chyba że umowa stanowi inaczej"...) i kod napisane od zera.

## Zbieżność fragmentu

Wzorzec `citation-content-matcher` z `chrisryugj/korean-law-mcp`
(MIT) - n-gram-Jaccard twierdzenia z najlepszym oknem źródła łapie „prawdziwe słowa, fałszywa
teza" (terminy obecne, ale rozproszone; żaden zwarty fragment nie odpowiada tezie). Tam bigramy
znakowe (koreański: 1 znak = sylaba); tu TRIGRAMY dla polskiego alfabetu łacińskiego (zmierzone
na fixture: bigram dawał szum 0.33 na rozproszeniu, trigram 0.15 przy parafrazie 0.45-0.78).
Wyłącznie sygnał (uwaga dla człowieka), nigdy samodzielna blokada. Kod i progi od zera.

## Porównanie na słowach

Pomysł, żeby różnice dzielić na twarde (liczba, przeczenie) i
pozostałe oraz żeby cytat rozbijać na segmenty w miejscach opuszczeń, pochodzi z
`altanziya/eu-ai-act-mcp` (Apache 2.0). Tam jest próg dopuszczalnych różnic; tu go nie ma -
każde inne słowo blokuje. Kod, polskie słowniki i reguły luki napisane od zera.

## Gradient weryfikacji

ISTNIENIE/TREŚĆ/FRAGMENT to adaptacja Existence/Content/Paragraph
z `jeannesulzer/international-criminal-tribunals-skills` (CC BY 4.0, Jeanne Sulzer / Impact
Litigation Lab, 2026). Zaadaptowano **ideę gradientu i regułę kalibracji**, nie kod ani treść -
ich biblioteka to dyscyplina promptowa pod web_fetch publicznych archiwów; tutaj to mechaniczny
silnik string-match pod lokalne źródła PL (RODO, zero-egress). Kod, prompty i reguły normalizacji
napisane od zera pod polskie realia (cudzysłowy „…", sygnatury SN/NSA/TSUE, CELEX).