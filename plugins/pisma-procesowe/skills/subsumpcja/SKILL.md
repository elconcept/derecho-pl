---
name: subsumpcja
description: >
  Sylogizm prawniczy (subsumpcja) - podciągnij przesłankę mniejszą (fakty) do większej (normy + wykładnia).
  Każdy krok wypowiedziany i sprawdzalny zamiast skoku od stanu faktycznego do tezy.
  Używaj z legal-adversarial (atak na sylogizm) i citation-grounding przy pisaniu/nalizie pisma procesowego.
  Wskaż słabe ogniwa: luki w argumentacji, ukryte założenia, sporne fakty, wątpliwą wykładnię. 
metadata:
  companion_skills: adversarial-review, citation-grounding, struktura-wyroku, request-router
---

# Subsumpcja PL - jawny sylogizm prawniczy
Subsumcja (sylogizm prawniczy): podejście major/minor/conclusion to klasyczna metoda polskiej dogmatyki prawa. 
Strukturyzuje rozumowanie przed oceną i decyzją.

**Błąd w opinii rzadko siedzi we wniosku - siedzi w przemilczanej przesłance.** 
Rozumowanie prawnicze to sylogizm: norma (przesłanka większa), fakty (przesłanka mniejsza), podciągnięcie i wniosek. 
Gdy któryś krok zostaje niewypowiedziany - „bo przecież oczywiste" - tam właśnie chowa się luka, którą znajdzie 
druga strona albo sąd. Ten skill zmusza, by każdy krok wypowiedzieć i oznaczyć, co jest pewne, a co sporne.

## Workflow
1. **Przesłanka większa (norma + wykładnia)** - zidentyfikuj normę prawną (przepis), a potem jej
   wykładnię: jak rozumiane są przesłanki normy (językowo, systemowo, celowościowo). Powołaną normę
   przekaż do citation-grounding do weryfikacji.
2. **Przesłanka mniejsza (fakty istotne)** - wypisz fakty, które mają znaczenie dla przesłanek normy.
   Oddziel oceny od faktów, następnie fakty bezsporne od spornych.
3. **Subsumcja (podciągnięcie)** - dla każdej przesłanki normy pokaż, który fakt ją spełnia (lub nie).
   To jest właściwa praca: dopasowanie faktu do znamienia normy.
4. **Wniosek** - skutek prawny wynikający z subsumcji.
5. **Test słabych ogniw** - oznacz: które przesłanki normy są sporne w wykładni, które fakty sporne
   dowodowo, jakie założenia przyjęto milcząco. To mapa dla adversarial-review

## Format wyjścia
```
ZAGADNIENIE: <pytanie prawne>

PRZESŁANKA WIĘKSZA (norma): <przepis> - "<treść/znamiona>"
  Wykładnia: <jak rozumiane są znamiona; rozbieżności w doktrynie/orzecznictwie>

PRZESŁANKA MNIEJSZA (fakty istotne):
  - bezsporne: <...>
  - sporne (dowodowo): <...>

SUBSUMCJA (znamię -> fakt):
  - <znamię 1> : spełnione przez <fakt> | NIE spełnione | sporne
  - <znamię 2> : ...

WNIOSEK: <skutek prawny>

SŁABE OGNIWA (do adversarial-review):
  - wykładnia: <które znamię sporne i dlaczego>
  - fakty: <co wymaga dowodu>
  - założenia milczące: <...>
```

## Granice
- Sylogizm porządkuje rozumowanie - nie zastępuje wykładni ani ustaleń dowodowych. Trafność normy,
  wykładni i oceny faktów należy zbadać w odrębnym kroku.
- Skill nie waży argumentów za i przeciw (od tego jest adversarial-review) - układa je tak,
  by atak i weryfikacja miały na czym pracować.
- Subsumcja zakłada normę o znamionach. Dla klauzul generalnych i ważenia zasad sam sylogizm bywa
  niewystarczający - oznacz to jako rozumowanie ważące, nie subsumpcyjne.


### Pięć warstw ochrony (przed każdym disclaimerem)
1. **Weryfikacja źródła** - przepisy i orzecznictwo z baz, nie z pamięci modelu.
2. **Klasa pewności** - każda teza prawna oznaczona: zweryfikowane / do sprawdzenia / nie używać.
3. **Kontrola przesłanek** - fakty od użytkownika sprawdza się przed analizą.
4. **Jawny zakres ujemny** - każdy skill mówi, czego NIE robi.
5. **Bramka człowieka** - uprawniona osoba sprawdza i zatwierdza wynik.

Jeśli błąd przeszedłby bez zatrzymania przez warstwy 1-5, wina jest w skillu. Naprawiamy narzędzie,
nie dopisujemy noty. Nota "to nie porada prawna" nie zatrzymuje błędu i nie przenosi odpowiedzialności.

### Tagi pewności
**Zweryfikowane**
źródło sprawdzone w sesji, z pełną sygnaturą: `(kodeks cywilny art. 415)`, `(wyrok SN II CSK NN/RR, SAOS)`.

**Do weryfikacji**
**Nie używać** dopóki nie zostanie zweryfikowane w wiarygodnym źródle (konektor prawa lub oficjalna baza).
Samo istnienie sygnatury nie wystarcza - treść trzeba sprawdzić.