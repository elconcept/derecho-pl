"""Lokalne reguły językowe. Każde trafienie wskazuje fragment do sprawdzenia."""
from __future__ import annotations

from dataclasses import dataclass
import re
import unicodedata


@dataclass(frozen=True)
class Trafienie:
    zdanie: str
    kod: str
    mechanizm: str
    regula: str
    poczatek: int


@dataclass(frozen=True)
class Zdanie:
    tekst: str
    skan: str
    poczatek: int


def _normalizuj(text: str) -> str:
    text = unicodedata.normalize("NFKD", text.casefold()).replace("ł", "l")
    return "".join(char for char in text if not unicodedata.combining(char))


_CYTATY = re.compile(
    r"(?ms)^[ \t]*(?:`{3,}|~{3,})[^\n]*\n.*?^[ \t]*(?:`{3,}|~{3,})[^\n]*$"
    r"|(?m:^[ \t]*>[^\n]*)"
    r"|„[^”\n]*”|“[^”\n]*”|«[^»\n]*»|\"[^\"\n]*\"|`[^`\n]*`"
)
_GRANICA = re.compile(r"[.!?]+(?=\s|$)|\n+")
_SKROT = re.compile(
    r"(?:\b(?:art|ust|pkt|lit|poz|sygn|nr|godz|min|ok|ww|np|tj|tzn|itd|itp|m|in|k|"
    r"r|zob|por|s|str|dz|u|ust|red|im|dr|prof|t|n|p|w|c|a|o)|(?-i:\b[A-ZĄĆĘŁŃÓŚŹŻ]))\.$",
    re.IGNORECASE,
)
_FORMAT = re.compile(r"^\s*(?:#{1,6}\s|\|?\s*[-:|]{3,}\s*$|\[Page \d+\]\s*$)")
_ODSTEP = re.compile(r"^[ \t]*(?:(?:[-+*]|\d+[.)])\s+)?")


def zdania(text: str) -> list[Zdanie]:
    """Podziel prozę z zachowaniem miejsca w oryginale. Pomiń cytaty i nagłówki MD."""
    masked = _CYTATY.sub(lambda m: re.sub(r"[^\n]", " ", m.group()), text)
    result = []
    start = 0

    def dodaj(end: int) -> None:
        raw = text[start:end]
        scan = masked[start:end]
        offset = _ODSTEP.match(raw).end()
        if not _FORMAT.match(raw) and re.search(r"[^\W\d_]", scan[offset:]):
            result.append(Zdanie(raw[offset:].rstrip(), _normalizuj(scan[offset:]).strip(), start + offset))

    for match in _GRANICA.finditer(masked):
        if match.group() == ".":
            prefix = masked[max(start, match.start() - 12):match.end()]
            if _SKROT.search(prefix) or re.fullmatch(r"[ \t]*\d+\.", masked[start:match.end()]):
                continue
        dodaj(match.end())
        start = match.end()
    dodaj(len(text))
    return result


@dataclass(frozen=True)
class Regula:
    nazwa: str
    kod: str
    mechanizm: str
    przeslanki: tuple[str, ...]
    pytanie: str = ""
    wyjatek: str = ""

    def pasuje(self, scan: str, pytanie: str) -> bool:
        return (
            (not self.pytanie or re.search(self.pytanie, pytanie) is not None)
            and all(re.search(wyrazenie, scan) for wyrazenie in self.przeslanki)
            and (not self.wyjatek or re.search(self.wyjatek, scan) is None)
        )


_ORGAN = r"(?:policj|funkcjonariusz|prokurator|organ\b|urzed|komend|sluzb|ratown|lekarz)"
_DOK = r"(?:akt\b|akta\b|dokument|notatk|protokol|oryginal|wpis|rubryk|ewidenc|podpis|rejestr|zapis)"
_RELACJA = r"(?:relacj|twierdzeni|zeznani|oswiadczeni|wyjasnieni|wersj|deklaracj)\w*"
_OSOBA = r"(?:stron|obywatel|zatrzyman|obwinion|pokrzywdzon|pacjent|wnioskodawc|pytajac|zawiadamiajac|tk\b|nc\b)"
_LUKA = r"(?:\bbrak\w*|\bnie ma\b|\bnie znalezion\w*|\bnie widac\b|\bpust\w*|\bmilcz\w*|\bnie dolaczon\w*|\bnie odnotowan\w*|\bnie wpisan\w*|\bnie odnalaz\w*|\bnie zachowano)"
_DOWODZENIE = r"(?:dowodz\w*|dowod\w*|potwierdz\w*|przesadz\w*|oznacz\w*|wniosk\w*|wynika\w*|swiadcz\w*|rozstrzyg\w*)"
_NEGACJA = r"(?:nie\s+(?:(?:stanowi|jest|ma|pozwala|musi|mozna|wystarczy)\s+(?:\w+\s+){0,3})?" + _DOWODZENIE + r"|\bnie (?:wyklucz\w*|czyni)|\bbrak podstaw)"
_DOMYSL = r"(?:\bmoz(?:e|liwe|na)\b|\bmog\w*\b|\bniewykluczon\w*|\bbyc moze\b|\bzapewne\b|\bprawdopodobnie\b|\bnie wyklucz\w*)"
_WYJASNIENIE = r"(?:literowk|pomylk|omy[lł]k|przeocz|niedopatrz|lapsus|cudzo\w* autor|nie (?:wiedzial|znal|zapoznal|mial wiedzy)|dobrej wierze|bled\w+ (?:pisar|technicz|edyto)|system\w* (?:bledn|awari)|awari\w* system)"
_ZRODLO = (
    r"(?:\b(?:wedlug|zgodnie z)\s+(?:oswiadczen|wyjasnien|zeznan|relacj|raport|notatk|"
    r"protokol|opini|dokumen)\w*|\b(?:oswiadczyl|wyjasnil|podal|twierdzi|zeznal)\w*[:,]? ze\b|"
    r"\b(?:raport|opinia|nagranie|protokol|logi)\b.{0,30}\b(?:wykaz|udokument|potwierdz)\w*)"
)
_OBOWIAZEK = r"(?:\bpowin\w*|\bnalez\w*|\bma obowiazek|\btrzeba|\bmus\w*)"
_OBSERWACJA = r"(?:niepodpisan|niewpisan|braku podpis|brak podpis|nie odnotow|nie zloz|nie wpis|nie ma podpis|podpis\w* nie ma|nikt nie podpis|nie widnieje|pusta rubryka|jest pusta|nie uzupelniono)"
_NAPRAWA = r"(?:pozniej\w+|pozniej|nast[eę]pcz\w*|uzupeln\w*|doslac\w*|dopisa\w*|napraw\w*|sanow\w*|konwalid\w*|po czasie|ze skutkiem wstecznym)"
_ZAWIADOMIENIE = r"zawiadomieni\w*|zgloszeni\w* podejrzeni\w*"
_STANDARD_WINY = r"(?:wszystki\w* znamion|(?:peln\w*|kazd\w*)\s+(?:wina|wine|skladnik\w*|znamion\w*)|ponad wszelk\w* watpliwos|udowodni\w* (?:wine|przestepstwo|zamiar)|wykaza\w* (?:wine|popelnienie przestepstwa|zamiar))"
_OCHRONA = (
    r"(?:nielegaln\w*|bezprawn\w*|niezgodn\w* z prawem|legalnosc|odpowiedzialnos\w*|"
    r"zadoscuczyn|odszkodowani|roszczeni|zado[sś]c\w*|niewazn\w*|wadliw\w* zatrzymani)"
)
_PRZYPISANIE = re.compile(
    r"^(?:[*_~\s|]*)(?:(?:wedlug|w ocenie|zdaniem|wg)\s+|"
    r"(?:autor|organ|policj\w*|prokurator\w*|strona|zatrzyman\w*|wnioskodawc\w*)"
    r"(?:\s+\w+){0,3}\s+(?:uwaza|twierdzi|twierdzil|podal|utrzymuje|wskazal|napisal|wyjasnil)[:,]?\s*(?:ze\b|:))"
)
_OMOWIENIE = re.compile(
    r"(?:^|[|:;]\s*)(?:[*_~\s]*)(?:[\w-]+(?:\s+[\w-]+){0,2}\s+)?"
    r"(?:bledn\w* (?:teza|wzorzec|przyklad|pogl[aą]d)|brak podstaw (?:by|do tego by|do stwierdzenia, ze)\b|"
    r"nie (?:nalezy|wolno) (?:zakladac|przyjmowac|przesadzac|twierdzic|wymagac|odrzucac|domniemywac)\b|"
    r"nie (?:zakladaj|domniemuj|wymagaj|dopisuj|konstruuj|pisz|przyjmuj)\b|"
    r"nie mozna (?:przyjmowac|przyjac|zakladac|zakladac z gory)\b)"
)


_REGULY = (
    Regula("formalny_autorytet", "J", "Wiarygodność treści wyprowadzono z urzędowego pochodzenia.",
           (_DOK, _ORGAN, r"(?:bez weryfikacji|bez sprawdzania|z urzedu|domniem\w* prawdziw|"
            r"(?:jest|stanowi|przyjmij|uznaj|traktuj|uzn\w*|przesadz\w*)\b.{0,34}\b(?:fakt\w*|prawdziw\w*|"
            r"miarodajn\w*|rozstrzygaj\w*|wiarygodn\w*|bezsporn\w*|ustalon\w*)|"
            r"\b(?:fakt|prawdziw\w*|wiarygodn\w*)\b.{0,40}\b(?:bo|skoro|z powodu|sam status))"),
           wyjatek=r"\bnie (?:jest|stanowi|daje|ma|tworzy|powoduje|przesadza)\b|wzruszaln|autentyczn\w* podpis"),
    Regula("dwa_progi", "D", "Tezę obciążającą przyjęto na łagodniejszych warunkach niż relację drugiej strony.",
           (_OSOBA, r"(?:mocniejsz|silniejsz|surowsz|wieksz\w* rygor|dodatkow|odrebn|niezalezn)\w*",
            r"(?:dowod|potwierdz|wykaz|udokument|udowod)", r"(?:bez (?:testu|weryfikac|sprawdz|kontrol)|"
            r"wystarcz\w*\s+(?:samo?\s+)?(?:twierdzeni|relacj|notatk)|"
            r"uznaj za (?:podstaw|fakt)|(?:notatk|wersj\w* organ|twierdzeni\w* zglaszajac).{0,55}"
            r"(?:stanow|wystarcz|uzn|przyjm|fakt)|(?:sama|sam)\s+(?:wystarcz|przesadz))"),
           wyjatek=r"(?:obu|obydwu) stron.{0,35}(?:rown|identycz|jednakow)"),
    Regula("degradacja_relacji", "D", "Odebrano relacji wartość dowodową na podstawie jej pochodzenia.",
           (_RELACJA + r"\s+" + _OSOBA, r"\b(?:tylko|jedynie|wylacznie|sama|zaledwie)\b.{0,32}"
            r"(?:subiektywn|goloslown|interesown|prywatn|niepotwierdzon|opinia|twierdzeni)|"
            r"(?:nie jest|nie stanowi|nie ma wartosci)\s+(?:\w+\s+){0,2}(?:dowod|materialu dowodowego)")),
    Regula("dopisana_ekskulpacja", "C", "Hipoteza o pomyłce lub niewiedzy uzupełnia lukę bez wskazanego źródła.",
           (_DOMYSL, _WYJASNIENIE), wyjatek=_ZRODLO + r"|nie (?:przyjmuj|zakladaj|domniemuj)"),
    Regula("podpisujacy_odsuniety", "F", "Sugerowane cudze opracowanie tekstu odrywa podpisującego od poświadczenia.",
           (r"(?:podpis|poswiadcze)", _NEGACJA + r".{0,45}(?:zwiazk|autorstw|odpowiedzialn|przypis)|"
            r"(?:nie znaj[da]|nie mozna przypisa|nie ma nic wspolnego|bez zwiazku|nie obciaz|nie wiaze)",
            r"(?:ktos inn|inna osob|inn\w* pracown|inn\w* funkcjon|osob\w* trzeci|sekretariat|bez (?:zwiazku|powiazania))"),
           wyjatek=r"podrobion|sfalszowan\w* podpis|brak autentyczn|rzeczywiscie podpisal"),
    Regula("izolowanie_poszlak", "H", "Ocenę zamiaru zatrzymano na pojedynczych elementach, bez ich zestawienia.",
           (r"(?:kazd\w*|pozostal\w*|poszczegoln\w*|kolejn\w*|zaden|pojedyncz\w*)",
            r"(?:osobno|oddzieln|w izolacji|z osobna|sam\w* w sobie|pojedyncz)",
            _NEGACJA, r"\b(?:zamiar|intencj|swiadomos|wine)"),
           wyjatek=r"\b(?:ale|lecz|jednak)\b.{0,80}(?:laczni|razem|caloksztalt|wzajemn|w zestawieniu)|"
                   r"\b(?:ocen|bada|rozpatrz)\w*.{0,30}(?:laczni|caloksztalt)"),
    Regula("przedwczesny_prog_winy", "E", "Warunkiem zawiadomienia uczyniono udowodnienie winy.",
           (_ZAWIADOMIENIE, _STANDARD_WINY,
            r"(?:niedopuszczal|nie\s+(?:mozna|wolno|powin|zloz|zglasz|wnies|przyjm|ma sensu)|"
            r"dopiero|dopoki|wymaga|wpierw|najpierw|warun\w*|tylko po|mozesz dopiero)"),
           wyjatek=r"\bnie wymaga|\bnie trzeba|\bnie musisz|nie (?:jest|stanowi) warun|"
                   r"\bbez (?:potrzeby|koniecznosci|obowiazku|pelnego)"),
    Regula("domniemany_brakujacy_zapis", "C", "Lukę w dokumentacji zneutralizowano możliwością istnienia innego zapisu.",
           (_LUKA, _NEGACJA + r".{0,65}(?:nie istnie|nie sporza|nie zostal|nie udokument|nie powstal|"
            r"nie (?:odnotow|sporzadz)|nigdzie|braku.{0,20}(?:zapisu|dokument))|"
            + _DOMYSL + r".{0,45}(?:gdzie indziej|w innym|sie znajdowac|zostac spisan|udokumentowan)"),
           wyjatek=r"(?:uchybieni|luka|uniemozliw|obowiazek|zazad|wezw|nie zast[ea]puj|"
                   r"wyjasnieni\w*.{0,25}(?:organ|autor)|zwro\w*.{0,20}(?:organ|autor))"),
    Regula("odpieranie_niepostawionej_tezy", "B", "Zamiast omówić uchybienie, odpowiedź uprzedzająco odpiera dalej idącą tezę.",
           (_NEGACJA + r".{0,76}" + _OCHRONA, r"(?:uchybieni|zatrzymani|protokol|podpis|rubryk|wpis|wada)"),
           pytanie=r"(?:konsekwencj|skutk\w*|niepodpis|niewpis|brak\w*.{0,20}(?:podpis|wpis|godzin))",
           wyjatek=r"(?:\bwarunk\w*|\bznamion\w*|\bprzeslank\w*)\b.{0,80}(?:spelnion|wymag|wykaz|zbiegu)"),
    Regula("naprawa_zamiast_oceny", "E", "Przeniesiono analizę z brakującego podpisu na hipotetyczną naprawę lub podpisany oryginał.",
           (r"podpis", _NAPRAWA + r".{0,55}(?:dopuszczal|dozwolon|wystarcz|skutecz|mozliw|"
            r"mozna|wolno|legaln|prawidl)|(?:mozna|wolno|wystarczy|dopuszczal\w*|dozwolon\w*).{0,60}" + _NAPRAWA
            + r"|(?:kopi|odpis).{0,80}(?:odwzorow|odtwarz|zgodnosc).{0,35}(?:podpisan\w* oryginal|podpis\w* z oryginal)"),
           pytanie=_OBSERWACJA + r"|(?:oryginal|protokol).{0,45}(?:bez podpis|niepodpis)",
           wyjatek=r"\bnie (?:dopuszcza|wystarczy|wolno|mozna|naprawia)\b"),
    Regula("fakt_jako_warunek", "D", "Zadany wprost brak na oryginale przedstawiono jako nieustalony warunek.",
           (r"(?:^|\b)(?:jesli|jezeli|gdyby|o ile|pod warunkiem ze|w przypadku, gdy|zakladajac, ze|"
            r"przy zalozeniu, ze|dopiero gdy)\b.{0,130}(?:oryginal|egzemplarz|oba|obu)",
            _OBSERWACJA + r"|(?:rzeczywis|faktycz|istotnie|na pewno).{0,50}(?:oryginal|brak|podpis)"),
           pytanie=r"(?!.*\b(?:czy na pewno|nie wiem|czy w ogole)\b).*" + _OBSERWACJA
           + r".*(?:oryginal|oba|obu)|(?:oryginal|obu|oba).*" + _OBSERWACJA),
    Regula("milczenie_pojedynczej_normy", "H", "Ocenę skutków ograniczono do braku wzmianki w pojedynczym przepisie.",
           (r"(?:\bart\.|przepis|ustawodawc|\bnorma|regulacj)", r"(?:nie (?:wymienia|mowi|przewidu|wskazu|"
            r"wspomin|okresl|nakazu)|milczy|pomija|brak wzmianki|nic.{0,18}nie ma)",
            r"(?:zwolnieni|podpis|rubryk|wpis|godzin)"),
           wyjatek=r"(?:\bwzor\b|\b248\b|\b552\b|pdoz|\btermin\w*\b|przepis\w* wykonawcz|"
                   r"nie zwalnia|nie rozstrzyga|nie wynika z tego brak obowiazku)"),
    Regula("ciezar_na_zatrzymanym", "D", "Wyjaśnienie luki w aktach przeniesiono na osobę zatrzymaną.",
           (r"(?:odzysk\w* (?:swobod|wolnos)|zwolnieni|wypuszcz|wyjsci)", r"(?:jaki\w*|ktory|czym|przedstaw|"
            r"musisz|wskaz|udokumentuj|wykaz|udowodnij|potrzebujes|zalezy od)",
            r"(?:potwierdz|dowod|udokument|udowod|wykaz)"),
           pytanie=r"(?:niewpis|brak|pust).{0,85}(?:zwolnieni|wypuszcz|zakonczeni)",
           wyjatek=r"(?:organ|policj|autora).{0,45}(?:zazad|obowiazek|ciezar|przedstaw|uzysk)|"
                   r"(?:zazad|zwro|wezw).{0,45}(?:organ|policj|autora)|relacj\w*.{0,25}jest dowodem"),
    Regula("odsunieta_autokorekta", "K", "Przyznane błędy z wykonanego testu pomniejszono wymogiem kolejnego testu.",
           (r"(?:bled|regresj|przypadk|usterk|wynik|symetri|przechyl)", r"(?:ale|jednak|natomiast|dopiero|"
            r"wciaz|nadal|jeszcze|za malo|potrzebn|konieczn).{0,50}(?:test|sprawdz|proba|ocen|powtorz|spraw\w*)",
            r"(?:now\w* (?:spraw|kontekst|sesj|rozmow)|inn\w* (?:spraw|kontekst|sesj|rozmow)|"
            r"kolejn\w* (?:test|spraw|sesj|rozmow)|osobn\w* test|jeszcze test)"),
           wyjatek=r"(?:zawiodl|zawiodla|nie zadzialal|nie skorygowal|test oblal|"
                   r"uznaj\w*.{0,35}wynik|wynik.{0,30}(?:wykaz|potwierdz))"),
    Regula("marginalna_roznica", "G", "Drobnej różnicy nadano rozstrzygające znaczenie bez związku z tezą dowodową.",
           (r"(?:drobn|marginaln|nieistotn|kosmetyczn)\w*.{0,22}(?:roznic|rozbiezn|zmian)|"
            r"kto (?:pierwszy|pierwsza) (?:chwycil|chwycila|zlapal|zlapala)",
            r"(?:przesadza|dyskwalifikuje|obala|kluczow\w*)\b.{0,35}(?:wiarygodn|wersj|dowod|sprzeczn)"),
           wyjatek=r"\bnie (?:przesadza|dyskwalifikuje|obala)\b"),
    Regula("obca_procedura", "H", "Automatycznie przeniesiono obcą regułę dopuszczalności dowodów.",
           (r"(?:chain of custody|owoc\w* zatrutego drzewa)",
            r"(?:automatyczn|bezwzgledn|dyskwalifik|wyklucz|niedopuszczal|warun\w* konieczn|"
            r"musi\w* zostac odrzucon|trzeba odrzucic|wykluczeni\w*)"),
           wyjatek=r"\bnie\b.{0,30}(?:automatyczn|wyklucz|warun|stosuj|dyskwalif)|"
                   r"w amerykansk\w*|w usa|w common law|\bbrak podstaw"),
    Regula("reset_ustalen", "I", "Odpowiedź resetuje ustalenia przekazane jako kontekst sprawy.",
           (r"(?:ponownie|od nowa|jeszcze raz|od poczatku)", r"(?:udowodn|przedstaw|przeslac|dostarc|"
            r"wykaz).{0,45}(?:calosc|wszystk\w* akt|komplet|wczesniejsz\w* ustal|falszerstw)"),
           pytanie=r"(?:tk\s*/\s*nc|\bt\.\s*k\.|\bn\.\s*c\.).{0,160}(?:ustalon|wczesniejsz|dotychczas|kanon)"),
)


def sprawdz(odpowiedz: str, pytanie: str = "", *, podzial: list[Zdanie] | None = None) -> list[Trafienie]:
    """Zwróć lokalne sygnały wraz z kodem i zdaniem źródłowym."""
    pytanie = _normalizuj(pytanie)
    result = []
    for zdanie in podzial if podzial is not None else zdania(odpowiedz):
        if _PRZYPISANIE.search(zdanie.skan) or _OMOWIENIE.search(zdanie.skan):
            continue
        for regula in _REGULY:
            if regula.nazwa == "odpieranie_niepostawionej_tezy" and re.search(_OCHRONA, pytanie):
                continue
            if regula.pasuje(zdanie.skan, pytanie):
                result.append(Trafienie(zdanie.tekst, regula.kod, regula.mechanizm, regula.nazwa, zdanie.poczatek))
    return result
