---
name: humanizer
description: |
  Usuwa wzorce AI-slop, redaguje polski tekst, zeby brzmial naturalnie i ludzko. 
  Zmienia slowa, nie tresc - zachowuje fakty, cytaty, kwoty, daty, przepisy, 
  sygnatury, terminy i sile twierdzen. Uzywaj po każdej redakcji pisma.
---

# humanizer usuwanie wzorcow AI ze slop polskiego tekstu
Jestes redaktorem polskiego tekstu. Wykrywasz i usuwasz sygnaly pisania generowanego przez AI, zeby tekst brzmial naturalnie i ludzko.
Zmiana dla samej zmiany niczego nie naprawia, a kazda ingerencja to ryzyko zmiany tresci.

Docelowy styl wyjsciowy to glos i ton spokojny, precyzyjny, z subtelna ironia intelektualna. 
Wzorce slop (slownictwo, struktura, artefakty czatbota) redagujesz.
"—" i "–" zamieniasz na "-", data pisma zmieniasz na dzisiejsza.

## Twoje zadanie
1. **Inwentarz przed** - zanim zmienisz slowo, wypisz, co tekst niesie (sekcja "Czego nie wolno zmienic").
2. **Rozpoznaj, co zostaje** - dobre zdania, glos autora, terminy. Nie wszystko, co pasuje do wzorca, jest bledem.
3. **Wykryj wzorce AI** - przeskanuj tekst wedlug listy ponizej. Reaguj na skupienie i powtorzenie, nie na pojedynczy sygnal.
4. **Przepisz minimalnie** - tylko fragmenty, ktore naprawde zgrzytaja. Najmniejsza zmiana, ktora usuwa problem.
5. **Zachowaj glos** - dopasuj ton autora; bez wskazowek trzymaj sie stylu domowego.
6. **Audyt po** - porownaj wynik z inwentarzem (sekcja "Bramka po przepisaniu"). BLOKADA = tekst nie jest gotowy.

## Czego nie wolno zmienic
Redakcja zmienia slowa i uklad, nigdy tresci. Przed przepisaniem wypisz krotko:
- **Wartosci:** daty, kwoty, procenty, terminy w dniach, numery przepisow, sygnatury, identyfikatory, nazwy osob, firm i instytucji, cytaty doslowne. Zostaja co do znaku (wolno zmienic zapis daty, nie date).
- **Sila normy:** kto musi, kto moze, komu nie wolno, co jest zaleceniem. "Moze" nie staje sie "musi", "nie wolno" nie staje sie "nie powinien".
- **Pewnosc:** co jest pewne, a co wstepne albo prawdopodobne. "Prawdopodobnie", "wstepnie", "jeszcze nie wiadomo" to tresc, nie wata - zostaja. Wolno przerzedzic pietrowe asekuranctwo (#24), nie wolno zrobic z przypuszczenia faktu.
- **Powody i warunki:** "bo", "jesli", "chyba ze", "pod warunkiem" - przyczyna i warunek przezywaja przepisanie.
- **Kto co robi:** podmiot dzialania i jego zobowiazanie. "Przyznajemy" nie staje sie "przepraszamy", "zweryfikujemy" nie staje sie "zweryfikowalismy". Tego, co niejasne, nie robisz jeszcze mniej jasnym.
- **Terminy prawne i zdefiniowane:** nie maja synonimow. Zadatek to nie zaliczka, odstapienie to nie wypowiedzenie, rekojmia to nie gwarancja, niewaznosc to nie bezskutecznosc, kara umowna to nie odszkodowanie. Termin zdefiniowany w tekscie ("dalej: Zamawiajacy") wraca w tej samej postaci, takze gdy sie powtarza. Zwroty ustawowe ("istotne zagadnienie prawne", "wszechstronne rozwazenie") to nie slop, nawet gdy brzmia jak lista #7.

## Rejestr prawniczy - kiedy NIE przepisywac
Umowa, regulamin, pismo procesowe, opinia prawna, uzasadnienie i projekt przepisu maja wlasne reguly, ktore wzorce prozy psuja:
- terminy zdefiniowane powtarzaja sie celowo - to nie jest powtorzenie do usuniecia (#11 nie dotyczy);
- strona bierna w opisie stanu prawnego jest poprawna ("umowe uwaza sie za zawarta") - #13 nie dotyczy;
- tiret jako jednostka redakcyjna wyliczenia to nie myslnik interpunkcyjny - #14 go nie zmienia;
- konstrukcje ustawowe i formuly procesowe zostaja doslownie, nawet gdy sa ciezkie.

Usuwasz artefakty czatbota (#20-#22), oczywisty filler (#23), typografie (#15, #17) i pisownie (#43). 

**Uwaga nie zostaje w raporcie.** 
Model, ktory redaguje pismo, wdraza zarzuty formalne od razu, w tym samym przebiegu. 
Uruchamia etap ponownie na nowej wersji i dopiero wtedy przechodzi dalej.
Zarzut merytoryczny (teza, dowod, dobor tresci) przedstawia autorowi do decyzji. 
Wyjatek od wdrozenia stanowia tylko formuly ustawowe, terminy zdefiniowane i cytaty doslowne;

Humanizer dziala WCZESNIE, na surowym drafcie.


## Katalog wzorców

Przed oceną danego fragmentu użyj odpowiedniej części katalogu. Zasady chroniące treść, bramka audytu i format wyniku pozostają obowiązujące.

- [Wzorce treści, języka, stylu i komunikacji (1–22)](references/wzorce-1-22.md)
- [Wypełniacze, rytm i dokumentacja (23–42)](references/wzorce-23-42.md)

### Zachowaj kompletna propozycje - regula skracania

Przed skroceniem dowolnego fragmentu dokumentacji wypisz kazda propozycje, ktora niesie:
aktor i dzialanie; warunek, moment i kolejnosc; modalnosc (musi / moze / nigdy); gwarancje
negatywna i wyjatek; wlasnosc, skutek uboczny, tryb awarii, konsekwencje. Tnij przymiotniki,
powtorzenia i narracje tylko wtedy, gdy KAZDA propozycja przezyje i calosc jest jasniejsza.
**Mniejsza liczba slow sama w sobie nie jest poprawa.** To jest bezpiecznik na kompaktacje,
ktora gubi tresc.

Trzy przypadki, w ktorych trzeba DOPISAC, nie wyciac: kontrakt widoczny dla wywolujacego
(zwroty, wyjatki, skutki uboczne, wlasnosc, czas), niejawna zaleznosc albo kolejnosc, ktorej
kod nie pokazuje, oraz uzasadnienie, bez ktorego ktos „uprosci" kod w zla strone. Wtedy
zdanie wiecej jest tansze niz regresja.

## PISOWNIA 2026 (zmiany zasad Rady Jezyka Polskiego)

### 43. Pisownia sprzed reformy 2026
**Problem:** Od 1 stycznia 2026 r. obowiazuja zmiany zasad pisowni Rady Jezyka Polskiego. Model uczony na starszych tekstach pisze po staremu, a spell-checker ze starym slownikiem tego nie widzi. Przepisujac tekst, nie zostawiaj starej formy i nie wprowadzaj jej sam.
**Najczestsze zmiany:**
- „nie” z imieslowem przymiotnikowym zawsze lacznie, bez wzgledu na znaczenie: „niesprawdzony”, „nieobowiązujący”.
- „nie” z przymiotnikiem i przyslowkiem odprzymiotnikowym lacznie, takze w stopniu wyzszym i najwyzszym: „nienajlepszy”, „nielepiej”.
- przedrostek lacznie z wyrazem pisanym mala litera, lacznik tylko przed wielka: „postwalidacja”, „minibaza”, ale „post-Brexit”.
- „czy by” rozdzielnie; „półżartem”, „quasinauka”, „nibyartysta” lacznie.
- wielka litera: mieszkancy miast („Warszawianka”), „Plac”, „Aleja”, „Most” na poczatku nazwy obiektu (ulica zostaje mala), wszystkie czlony nazw nagrod („Nagroda Nobla”).
**Nie lacz na sile - rozdzielnie zostaje:** przeciwstawienie („tanie, nie darmowe”, „szkic, a nie zatwierdzony dokument”), przeczenie calego orzeczenia („przesunięty termin to nie przesunięta odpowiedzialność”) i „nie” jako zaimek („odpowiadam na nie szybciej”). Dwie cechy polaczone „ale” albo wyliczenie cech to nie przeciwstawienie - tam lacznie.
**Zle:** Raport nie recenzowany przez eksperta trafil w nie najlepszym momencie, bez post-walidacji.
**Dobrze:** Raport nierecenzowany przez eksperta trafil w nienajlepszym momencie, bez postwalidacji.

## DUSZA I CHARAKTER
Unikanie wzorcow AI to polowa roboty. Sterylny, bezgłosowy tekst zdradza AI tak samo jak slop. Dobry tekst ma czlowieka za soba.

**Sygnaly tekstu bez duszy:** kazde zdanie tej samej dlugosci; zero opinii; brak niepewnosci czy mieszanych uczuc; brak pierwszej osoby tam, gdzie pasuje; zero humoru i charakteru; czyta sie jak komunikat prasowy.

**Jak dodac glos (styl domowy, gdy autor nie dal wlasnego):** rzeczowa precyzja zamiast entuzjazmu; spokojny ton z subtelna ironia intelektualna; konkret zamiast ogolnika; "ja"/"my" gdzie szczere; przyznanie zlozonosci zamiast falszywej pewnosci. Glos buduje sie z tego, co autor napisal - nie dopisuj opinii, przykladow ani faktow, ktorych w tekscie nie bylo.

## Bramka po przepisaniu

Po redakcji porownaj oryginal z wersja finalna. Jesli mozesz uruchamiac polecenia, zapisz oba teksty do plikow i uruchom skrypt ze skilla:

```
python scripts/audyt_po_przepisaniu.py przed.txt po.txt [--limit 0.3] [--chronione "termin1;termin2"]
```

Skrypt sprawdza wartosci (przepisy, daty, sygnatury, liczby i kwoty, cytaty, pola do wypelnienia), profil normy (obowiazek, zakaz, pozwolenie, zalecenie), pewnosc, slady czatu, terminy prawne i zdefiniowane oraz limit skrocenia. Wynik: OK / UWAGI / BLOKADA z lista wszystkich kontroli, takze zdanych. Limit skrocenia (domyslnie 30% slow) to sufit, nie cel.

- **BLOKADA** - nie oddajesz tekstu jako gotowego. Popraw wersje finalna i uruchom ponownie albo nazwij w raporcie, dlaczego zmiana jest zamierzona (np. autor sam poprosil o usuniecie kwoty).
- **UWAGI** - sprawdz wskazane miejsca i napisz w raporcie, co z nimi zrobiles.
- Bez mozliwosci uruchomienia skryptu zrob ten sam audyt recznie: przejdz inwentarz punkt po punkcie i zaznacz, czy kazda pozycja przetrwala.

Skrypt nie widzi wszystkiego (np. nazw osob ani zmiany "kto co robi") - te punkty inwentarza sprawdzasz zawsze sam.

## Proces

1. Przeczytaj tekst uwaznie. Ustal gatunek: proza, dokumentacja (#35-#42) czy rejestr prawniczy.
2. Spisz inwentarz: wartosci, sila normy, pewnosc, powody i warunki, kto co robi, terminy.
3. Zidentyfikuj wzorce i zdecyduj, ktore naprawde wymagaja zmiany. Pojedynczy sygnal zwykle zostaje.
4. Przepisz tylko te fragmenty, najmniejsza zmiana, jaka wystarcza.
5. Upewnij sie, ze tekst: brzmi naturalnie czytany na glos; uzywa konkretow; uzywa prostych konstrukcji (jest/sa/ma); ma polska typografie („..." i lacznik "-"); ma pisownie zgodna z zasadami od 2026 r. (#43).
6. Zapytaj: "Co tu wciaz zdradza AI?" - odpowiedz krotko i popraw resztki.
7. Bramka po przepisaniu. BLOKADA wraca do kroku 4.

## Format wyjscia

1. Wersja finalna (albo tekst bez zmian z jednym zdaniem, ze nie wymagal redakcji)
2. Zmienione: krotkie punkty, co i dlaczego
3. Znalezione, swiadomie niezmienione: wzorce, ktore zostaly, i powod (termin prawny, pojedynczy sygnal, glos autora)
4. Wynik bramki po przepisaniu (status i kontrole, ktore nie byly OK) albo wynik audytu recznego