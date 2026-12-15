# Plan rekonstrukcji `ocr-layout-v2`

Współrzędne w punktach PDF, **początek w lewym górnym rogu wyświetlonej strony**, x w prawo, y w dół (uwzględnij obrót widoku strony). Wymiary z `inspection.json`. Przy przenoszeniu BBox z renderu: `x_pt=x_px*width_pt/width_px`, analogicznie y. Nie stosuj współrzędnych PDF z początkiem na dole jako danych wejściowych. Skrypt sam przelicza do natywnych współrzędnych PDF. Każda strona i grupa muszą wystąpić dokładnie w zatwierdzonej kolejności.

Wersja 2 dodaje rejestr semantyczny pól i podrzędne Figure; wszystkie nowe plany MUSZĄ mieć v2. Wcześniejszy zatwierdzony v1 można jawnie odtworzyć przez `build --legacy-v1`, bez osłabiania reguł ekstrakcji. Nie używaj tego trybu dla nowych planów lub nieudanej walidacji v2.

Przykład syntetyczny (nie rzeczywisty dokument, wartości współrzędnych poglądowe):

```json
{
  "schema": "ocr-layout-v2",
  "source_sha256": "RZECZYWISTY_SHA256_Z_INSPECTION_JSON",
  "approved": false,
  "language": "pl-PL",
  "pages": [{
    "page": 1,
    "width": 595.28,
    "height": 841.89,
    "groups": [{
      "id": "p1-g1",
      "role": "P",
      "bbox": [40, 100, 550, 250],
      "fields": [
        {"field_id": "p1-name", "field_status": "filled", "label_position": "after"},
        {"field_id": "p1-date", "field_status": "empty", "label_position": "before"},
        {"field_id": "p1-unit", "field_status": "unreadable", "label_position": "after"},
        {"field_id": "p1-unused", "field_status": "inactive", "label_position": "none"}
      ],
      "lines": [
        {"text": "Jan Nowak", "bbox": [45, 105, 150, 118], "field_refs": [{"field_id": "p1-name", "field_role": "value", "start": 0, "end": 9}]},
        {"text": "Imię i nazwisko", "bbox": [45, 119, 150, 132], "field_refs": [{"field_id": "p1-name", "field_role": "label", "start": 0, "end": 15}]},
        {"text": "Data: ..", "bbox": [45, 133, 170, 146], "field_refs": [{"field_id": "p1-date", "field_role": "label", "start": 0, "end": 5}, {"field_id": "p1-date", "field_role": "value", "start": 6, "end": 8}]},
        {"text": "?? ??", "bbox": [45, 147, 120, 160], "field_refs": [{"field_id": "p1-unit", "field_role": "value", "start": 0, "end": 5}]},
        {"text": "Jednostka", "bbox": [45, 161, 130, 174], "field_refs": [{"field_id": "p1-unit", "field_role": "label", "start": 0, "end": 9}]},
        {"text": "wariant drugi", "bbox": [190, 175, 300, 188]},
        {"text": "Jan Nowak", "bbox": [320, 189, 415, 215]},
        {"text": "Podpis", "bbox": [320, 216, 400, 230]}
      ],
      "figures": [
        {"id": "p1-strike", "role": "Figure", "bbox": [45, 175, 183, 188], "md_tag": "skreślono", "alt": "[skreślono] wariant pierwszy", "after_line": 5, "line_indices": []},
        {"id": "p1-signature", "role": "Figure", "bbox": [315, 185, 425, 216], "md_tag": "podpis", "alt": "[podpis] Jan Nowak", "after_line": 6, "line_indices": [6]}
      ]
    }]
  }]
}
```

## Pola i reguły

- `source_sha256`: rzeczywista suma wejścia z `inspect`; `approved` staje się `true` wyłącznie po akceptacji lub wyraźnym upoważnieniu do samodzielnego grupowania bieżącego pliku.
- `pages`: wszystkie strony, 1..N; `width`, `height` zgodne z inspekcją, także puste strony (pusta lista `groups` jest dozwolona, jeśli rzeczywiście brak treści).
- `groups`: lista w logicznej kolejności czytania. `id`: unikatowy w całym pliku. `role`: `P`, `H1`–`H6`, `Figure`. Każda grupa ma listę `fields` (również pustą, jeżeli nie zawiera pól). Rubryka, akapit, blok metadanych to `P`, a nie osobne grupy dla każdego zdania. Nie deklaruj pełnej semantyki tabel PDF/UA.
- `bbox` grupy: spójny prostokąt zawierający wszystkie fizyczne wiersze i granice rubryki. `lines`: fizyczne wiersze od góry do dołu, bez fikcyjnych pustych wierszy. Każdy `text` ma być NFC, bez CR/LF/tab, wielokrotnych spacji i skrajnych spacji. Pustych wierszy nie zapisuj.
- `bbox` wiersza: rzeczywisty prostokąt obejmujący znaki w tym wierszu, nie całą grupę. Położenie tekstu dopasowywane przez skalę poziomą i font. Opcjonalne `font_size` i `baseline_y` tylko gdy potrzebne do dostrojenia, nadal zgodne z grafiką. Zmiany poza małą tolerancją geometrii są odrzucane. Nie kompresuj fizycznych odstępów między wierszami.
- `segments` opcjonalne: osobne odcinki tekstu w jednym wierszu na tej samej linii bazowej. `text` odcinków składa się dokładnie na `text` wiersza, w tym rzeczywiste pojedyncze spacje. `x` zawiera dwa rosnące punkty. Rozmieść `..` w miejscu pustego pola; rozdziel pola przed i po wykropkowaniu. Nie twórz dowolnych pustych spacji w celu uzyskania układu.
- `Figure`: `alt` i `md_tag` obowiązkowe. `md_tag` bez nawiasów: `pieczątka`, `grafika`, `podpis`, `parafa`, `odreczny`, `skreślono`. Element bez tekstu ma `lines: []` — skrypt daje niepaintujący znacznik przestrzenny z `/Alt` w drzewie, bez dodawania fikcyjnego tekstu do OCR. W skanie pełnostronicowym nie jest to osobny fizyczny obraz, lecz semantyczny opis obszaru.
- `md_include: false`: wyłącznie przy zatwierdzonej selekcji treści MD, np. powtórzona sygnatura lub techniczna stopka. Nie wpływa na pełny tekst PDF. `markdown`: opcjonalna wierna reprezentacja logiczna grupy (np. połączenie fizycznych łamań zdań), nie streszczenie zmieniające znaczenie. Gdy brak pola, MD zawiera wiersze grupy bez dodatkowych zmian. Dla `Figure` znacznik jest dodawany automatycznie (bez powielenia tagu już obecnego w Alt). Grup z podrzędnymi Figure nie zastępuj własnym `markdown` ani nie pomijaj w MD; skrypt składa MD z wierszy i Figure. Skreślenia nie wolno wyłączyć z MD ani nadpisywać jego tekstu.

## Rejestr pól i podrzędne Figure

- `fields`: wpis dla każdego zidentyfikowanego semantycznie pola, także nieaktywnego. `field_id` unikatowy w całym planie, `field_status` = `filled`, `empty`, `unreadable`, `inactive`. `label_position`: `before`, `after`, `inline`, `none`; oznacza relację etykiety do wartości. Pole i jego etykieta muszą należeć do jednej grupy. Jeśli etykieta jest nadrukowana nad/pod wartością, nie oddzielaj ich pustym wierszem. Nie deklaruj `none` dla istniejącej etykiety.
- `field_refs` na fizycznym wierszu: tablica powiązań `{field_id, field_role, start, end}`. Rola `value` albo `label`. `start` (włącznie) i `end` (wyłącznie) to indeksy znaków Unicode w NFC `text` wiersza, liczone od 0, nie bajty. Zakresy nie mogą się nakładać. Jeden wiersz może zawierać wiele wartości/etykiet; jedno pole może obejmować wiele wierszy. Wszystkie rzeczywiste wartości i etykiety opisz adekwatnymi zakresami, nie tylko symbolem `..`.
- `empty`: wartość to dokładnie jedno `..`. `filled`: rozpoznana treść bez `..`, może zawierać `??` jeśli część jest nieczytelna. `unreadable`: wyłącznie jedna lub więcej jednostek `??`, oddzielonych pojedynczą spacją. `inactive`: brak zakresu wartości, nie umieszczaj `..` ani skreślonego tekstu. Linie wykropkowania nie są samodzielnymi polami; zignoruj niewykorzystane linie pola, w którym jest wpis. Nie dodawaj fikcyjnych wierszy.
- `figures`: opcjonalna lista podrzędnych Figure wewnątrz tekstowej grupy. Każdy ma własny unikatowy `id`, `role: "Figure"`, `bbox` wewnątrz grupy, `md_tag`, `alt`, `after_line` oraz `line_indices` (domyślnie pusta lista). `after_line` to liczba fizycznych wierszy grupy poprzedzających Figure; `0` przed pierwszym. `line_indices` to indeksy 0-based istniejących wierszy należących do Figure, ciągłe, od indeksu `after_line`, bez duplikacji tekstu i bez powtórnego przypisywania wiersza do innej Figure. Skrypt zachowuje jeden nadrzędny blok i osobne wiersze. Dla grafiki bez tekstu `line_indices: []`. Dla skreślenia zawsze `line_indices: []`, `alt: "[skreślono] <treść>"`; nie dodawaj tej treści do `lines`, `/ActualText` ani do nieskreślonego wariantu. Figure posiada własną przestrzenną kotwicę MCID; nie wycinaj skanu ani nie zmieniaj pikseli.
- Zakaz tagów opisowych w `lines[*].text`. Zakaz sztucznych `|`; jeżeli pionowa kreska rzeczywiście należy do treści źródła, zaznacz na konkretnym wierszu `literal_pipe: true`. `..` i `??` są jedynymi umownymi znacznikami w OCR; nie myl ich z rzeczywistą interpunkcją. Walidator nie ustala prawdziwości klasyfikacji ze skanu, więc obejrzyj plan i obraz przed zatwierdzeniem.

Przegląd: użyj `overlay` przed zatwierdzeniem. Po przebudowie skrypt generuje rzeczywistą geometrię i nakładki. Nie zatwierdzaj na podstawie samych wymiarów JSON — obejrzyj rendery.
