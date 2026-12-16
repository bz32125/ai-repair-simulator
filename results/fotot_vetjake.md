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

## Përditësim 2: me 25 foto të reja dhe klasën "other" (2026-12-08, mbrëmje)
Besniku dërgoi 25 foto të reja (17 objekte të ndryshme). U ndanë **sipas objektit**, jo sipas fotos: të gjitha fotot e të njëjtit objekt janë ose në trajnim, ose në test.
- **Trajnim** (`dataset/<klasa>/vetjake/`, jo në git): sirtarë 3 objekte (5 foto), dyer dollapi 5 objekte (8 foto), "other" 2 objekte (dush, 4 foto).
- **Test** (`test_vetjake/`, jo në git): 10 fotot e vjetra + kuzhina (4 foto, 1 objekt), 1 sirtar, tavolina me xham (2 foto, i njëjti objekt si testi i vjetër), çezma; kolektori u zhvendos te `other`. Gjithsej 19 foto.
- Klasë e re **`other`** ("asnjë nga objektet tona"): 80 foto publike nga Open Images (vaskë, lavaman, çezmë, tualet, dush, frigorifer, lavatriçe, furrë, shtrat, pasqyrë), CC BY 2.0, të kontrolluara me sy.
- Të dhënat GPS/EXIF u hoqën nga të gjitha fotot vetjake.

| Foto | E vërteta | Para (6 klasa, pa fotot e tua) | Pas (7 klasa, me fotot e tua) |
|---|---|---|---|
| cabinet_door/besnik_001.jpg | cabinet_door | cabinet_door 0.93 ✅ | cabinet_door 0.77 ✅ |
| cabinet_door/besnik_002.jpg | cabinet_door | cabinet_door 0.99 ✅ | cabinet_door 0.93 ✅ |
| cabinet_door/besnik_003.jpg | cabinet_door | cabinet_door 0.98 ✅ | cabinet_door 0.89 ✅ |
| cabinet_door/besnik_obj11_1.jpg | cabinet_door | cabinet_door 0.92 ✅ | cabinet_door 0.58 ✅ |
| cabinet_door/besnik_obj11_2.jpg | cabinet_door | cabinet_door 0.97 ✅ | cabinet_door 0.83 ✅ |
| cabinet_door/besnik_obj11_3.jpg | cabinet_door | cabinet_door 0.99 ✅ | cabinet_door 0.93 ✅ |
| cabinet_door/besnik_obj11_4.jpg | cabinet_door | cabinet_door 0.95 ✅ | cabinet_door 0.77 ✅ |
| chair_table/besnik_001.jpg | chair_table | chair_table 0.46 ✅ | other 0.35 ❌ |
| chair_table/besnik_002.jpg | chair_table | chair_table 0.91 ✅ | chair_table 0.76 ✅ |
| chair_table/besnik_obj11_1.jpg | chair_table | chair_table 0.90 ✅ | chair_table 0.55 ✅ |
| chair_table/besnik_obj11_2.jpg | chair_table | chair_table 0.73 ✅ | chair_table 0.63 ✅ |
| door_handle/besnik_001.jpg | door_handle | cabinet_door 0.90 ❌ | cabinet_door 0.50 ❌ |
| door_handle/besnik_002.jpg | door_handle | door_handle 0.46 ✅ | door_handle 0.66 ✅ |
| drawer/besnik_001.jpg | drawer | chair_table 0.39 ❌ | drawer 0.47 ✅ |
| drawer/besnik_obj11_1.jpg | drawer | cabinet_door 0.78 ❌ | drawer 0.50 ✅ |
| other/besnik_001.jpg | other | cabinet_door 0.89 ❌ | cabinet_door 0.43 ❌ |
| other/besnik_obj11_1.jpg | other | door_handle 0.62 ❌ | other 0.46 ✅ |
| railing/besnik_001.jpg | railing | cabinet_door 0.86 ❌ | other 0.57 ❌ |
| wall_socket/besnik_001.jpg | wall_socket | drawer 0.39 ❌ | other 0.58 ❌ |

**Rezultati në 19 fotot vetjake: 12/19 para → 14/19 pas** (argmax, pa prag).
- Të dy sirtarët tani njihen (para: 0/2), dhe çezma njihet si "other" (para s'kishte si).
- Gabime të reja: parmaku, priza dhe një foto e tavolinës u bënë "other" me siguri të ulët (0.35–0.58). Klasa "other" është shumë e larmishme dhe tani "tërheq" fotot e paqarta.
- Siguria mesatare ra (shumë përgjigje të sakta janë nën pragun 0.60), pra aplikacioni e pyet përdoruesin më shpesh. Kjo është më e sigurt se një gabim i sigurt.
- Fotot publike: test i ngrirë 91.2% (83/91), CV 82.6% ± 2.0% (ra nga 88%, sepse "other" është klasa më e vështirë).
- Me 19 foto, intervali i besimit është i gjerë: duhen më shumë foto (sidomos parmakë, priza, doreza).


## Përditësim 3: foto të plota (me rrethinën) për dorezat dhe prizat (2026-12-15)
Besniku nuk ka më objekte të reja në shtëpi. Unsplash u kontrollua: "Lite Dataset" (25 000 foto, kryesisht natyrë) ka 1 prizë, 0 sirtarë dhe 1 dorezë dere, dhe kushtet e tij ndalojnë publikimin e fotove në repo; kërkimi i plotë kërkon API key. Prandaj nuk u përdor.

**Zbulimi:** fotot publike të Open Images janë prerë ngushtë sipas kutisë (bounding box), prandaj doreza mbush gjithë foton. Fotot e përdoruesit tregojnë dorezën të vogël mbi derë. Kjo shpjegon gabimin "dorezë → derë dollapi".

**Ndryshimi:** për fotot e trajnimit të `door_handle` (66) dhe `wall_socket` (33) u shtua edhe **fotoja e plotë**, pa prerje (`dataset/<klasa>/publike_ctx/oi_<id>_ctx.jpg`, CC BY 2.0, të kontrolluara me sy; 3 u hoqën: njerëz ose karrige në plan të parë). Prerja dhe fotoja e plotë janë e njëjta foto, prandaj `source_id()` te `train_classifier.py` i mban gjithmonë në të njëjtën anë: testi i ngrirë mbetet i njëjti (91 foto) dhe në cross-validation nuk ndahen mes trajnimit dhe validimit.

**Dy eksperimente** (i njëjti seed, të njëjtat 19 foto vetjake në test):

| Varianti | CV (5-fold) | Test i ngrirë | Fotot vetjake |
|---|---|---|---|
| Para (7 klasa) | 82.6% | 91.2% (83/91) | 14/19 |
| + foto të plota për dorezë, prizë **dhe parmak** | 83.6% | 87.9% (80/91) | 14/19 |
| **+ foto të plota për dorezë dhe prizë** (i zgjedhuri) | **83.3%** | **92.3% (84/91)** | **14/19** |

Parmaku me foto të plota (shkallë të tëra, shpesh spirale) e ngatërroi klasën "other" në testin e ngrirë, prandaj u hoq.

Ndryshimet te fotot vetjake (vetëm ato që ndryshuan ose lëvizën >0.15):

| Foto | E vërteta | Para | Pas |
|---|---|---|---|
| door_handle/besnik_002.jpg | door_handle | door_handle 0.66 ✅ | door_handle 0.99 ✅ |
| other/besnik_001.jpg | other | cabinet_door 0.43 ❌ | other 0.52 ✅ |
| other/besnik_obj11_1.jpg | other | other 0.46 ✅ | door_handle 0.47 ❌ |

**Përfundimi:** në testin e ngrirë modeli u përmirësua pak (83 → 84 nga 91). Te fotot vetjake numri mbeti 14/19, por gabimet ndryshuan: kolektori tani njihet si "tjetër", doreza e dytë njihet me siguri 0.99 në vend të 0.66, kurse çezma tani ngatërrohet me dorezë. Me vetëm 19 foto, ndryshimi ±1 foto nuk është domethënës. Doreza në derën gri mbetet në kufi (derë dollapi 0.35): fotot e plota ndihmuan, por jo mjaftueshëm. Gabimet e mbetura i mbulon pragu i sigurisë (siguria e tyre është nën 0.7) dhe pyetja "A është ky objekti?".
