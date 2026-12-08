# Test me fotot vetjake (shtëpia e Besnikut), 2026-12-08

11 foto me telefon (iPhone), të zvogëluara në max 512 px, pa EXIF/GPS. Modeli: MobileNetV3-Small i trajnuar vetëm me 208 foto publike
(`models/classifier.weights.h5`); këto foto nuk u përdorën në trajnim. Pragu i sigurisë në aplikacion: 0.60 (nën të, aplikacioni pyet "cili objekt?").

| Foto | Objekti i vërtetë | Modeli tha | Siguria | Rezultati |
|---|---|---|---|---|
| cabinet_door/besnik_001 | derë dollapi (dollap i ulët) | cabinet_door | 0.90 | ✅ |
| cabinet_door/besnik_002 | derë dollapi (dollap i lartë) | cabinet_door | 0.98 | ✅ |
| cabinet_door/besnik_003 | derë dollapi (këpucore) | cabinet_door | 0.98 | ✅ |
| chair_table/besnik_001 | tavolinë anësore me xham | chair_table | 0.46 | 🟡 e saktë, por nën prag: pyet përdoruesin |
| chair_table/besnik_002 | karrige zyre | chair_table | 0.95 | ✅ |
| door_handle/besnik_001 | dorezë në derë gri | cabinet_door | 0.87 | ❌ ngatërroi derën me derë dollapi |
| door_handle/besnik_002 | dorezë + bravë në derë druri | door_handle | 0.62 | ✅ |
| drawer/besnik_001 | sirtar i hapur | chair_table | 0.39 | 🟡 gabim, por nën prag: pyet përdoruesin |
| _jashte/besnik_001 | kolektor tubash uji (jashtë fushës, UJË) | cabinet_door | 0.88 | ❌ s'ka klasë "tjetër" |
| _jashte/besnik_002 | parmak xhami shkallësh (jashtë fushës) | cabinet_door | 0.87 | ❌ s'ka klasë "tjetër" |
| _jashte/besnik_003 | kornizë prize/instalim në mur (jashtë fushës, RRYMË) | cabinet_door | 0.70 | ❌ s'ka klasë "tjetër" |

## Përmbledhje
- **8 foto të 4 objekteve: 6/8 të sakta (75%)**, kundrejt 87% në cross-validation me foto publike. Me vetëm 8 foto, intervali është shumë i gjerë (afërsisht 41–93%), prandaj duhen më shumë foto.
- Me pragun 0.60: 5 të sakta dhe të sigurta, 1 gabim i sigurt (dorezë → derë dollapi), 2 raste ku aplikacioni pyet përdoruesin.
- **Problemi më i madh:** 3 objektet jashtë fushës u njohën si "derë dollapi" me 70–88% siguri. Modeli ka vetëm 4 klasa dhe nuk mund të thotë "nuk e di".
  Dy prej tyre (tubat e ujit, priza) janë raste sigurie: këtu na mbrojnë porta e sigurisë në tekst, vision LLM (me key) dhe hapi i ri "A është ky objekti?".
- Ngatërrimi kryesor: çdo gjë me një panel të sheshtë vertikal (derë, mur, xham) bëhet "cabinet_door".

## Hapat e ardhshëm
1. Edhe 32 foto që të kemi 10 për objekt: cabinet_door +7, door_handle +8, chair_table +8, drawer +9.
2. 10–20 foto "jashtë fushës" (priza, tuba, dritare, shkallë, mure) për një klasë të 5-të `other`, që modeli të mësojë të thotë "nuk e di".
3. Pastaj: rritrajnim me një pjesë të fotove vetjake dhe testim në pjesën tjetër (`python train_classifier.py --extra-test test_vetjake`).

## Përditësim: modeli me 6 klasa (2026-12-08, më vonë)
U shtuan 2 klasa nga Open Images (CC BY 2.0): `railing` (49 foto parmakësh) dhe `wall_socket` (43 foto prizash/çelësash). Kapaku i gypave të ujit trajtohet si "derë dollapi" (i njëjti mekanizëm: mentesha + vida).
Cross-validation 88.3% ± 4.3%, test i ngrirë 90.4% (66/73). Komanda: `python train_classifier.py --cv 5 --extra-test test_vetjake`.

| Foto | Objekti i vërtetë | Modeli tha | Siguria | Rezultati |
|---|---|---|---|---|
| cabinet_door ×3 | derë dollapi | cabinet_door | — | ✅ ×3 |
| chair_table ×2 | tavolinë / karrige | chair_table | — | ✅ ×2 |
| door_handle/besnik_001 | dorezë në derë gri | cabinet_door | 0.90 | ❌ |
| door_handle/besnik_002 | dorezë + bravë | door_handle | 0.46 | 🟡 e saktë, nën prag |
| drawer/besnik_001 | sirtar i hapur | chair_table | 0.39 | ❌ nën prag: pyet përdoruesin |
| railing/besnik_001 | parmak xhami | cabinet_door | 0.86 | ❌ |
| wall_socket/besnik_001 | prizë në mur | drawer | 0.39 | ❌ nën prag |

**Rezultati: 6/10 (60%).** Te fotot publike modeli bën 90%, te fotot e shtëpisë 60%: kjo quhet *domain shift* (ndryshim i domenit): fotot e Flickr-it nuk duken si fotot e telefonit në shtëpi.
Zgjidhja: ~10 foto vetjake për çdo objekt te `dataset/<klasa>/vetjake/` dhe rritrajnim. Deri atëherë na mbrojnë hapi "A është ky objekti?" dhe porta e sigurisë (për prizën asistenti lejon vetëm vidën e kapakut, me siguresë të fikur).
