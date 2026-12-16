# Dataseti i fotove (Data Card e shkurtër)

| Klasa | Publike: trajnim | Publike: test i ngrirë | Gjithsej publike | Vetjake |
|---|---|---|---|---|
| cabinet_door (derë dollapi) | 44 | 12 | 56 | 8 trajnim (5 objekte) + 7 test |
| chair_table (karrige/tavolinë) | 47 | 14 | 61 | 4 test |
| door_handle (dorezë dere) | 69 + 66 të plota | 13 | 82 (+66) | 2 test |
| drawer (sirtar) | 48 | 16 | 64 | 5 trajnim (3 objekte) + 2 test |
| railing (parmak shkallësh, edhe me xham) | 41 | 8 | 49 | 1 test |
| wall_socket (prizë/çelës drite) | 33 + 33 të plota | 10 | 43 (+33) | 1 test |
| other (asnjë nga këto: vaskë, lavaman, frigorifer, shtrat…) | 62 | 18 | 80 | 4 trajnim (2 objekte) + 2 test |
| **Gjithsej** | 344 + 99 të plota | 91 | **435 (+99)** | 17 trajnim + 19 test |

## Burimi dhe licenca
- Të gjitha fotot publike vijnë nga **Google Open Images V7** (foto nga Flickr), secila me licencë **CC BY 2.0**.
  Për çdo foto, `photo_sources_publike.csv` ka: autorin, faqen origjinale, licencën, ID-në në Open Images dhe ndarjen (train/test).
- Wikimedia Commons ishte i bllokuar nga rrjeti i mjedisit tonë, prandaj u përdor Open Images (licencë po aq e lirë, me autor për çdo foto).
- **Ndryshime:** çdo foto është prerë sipas kutisë (bounding box) që kanë vizatuar anotuesit e Open Images, me 8% kufi, dhe zvogëluar në max 512 px.
- **Foto të plota (2026-12-15):** për dorezat dhe prizat e trajnimit, te `publike_ctx/` është edhe e njëjta foto **pa prerje** (`oi_<id>_ctx.jpg`), që modeli të shohë objektin edhe të vogël mbi derë ose mur, si në fotot e telefonit. Ato janë gjithmonë në trajnim, në të njëjtën anë me prerjen e tyre (`source_id()` te `train_classifier.py`). Shih `results/fotot_vetjake.md`, Përditësimi 3.

## Si u zgjodhën
1. U morën kutitë e klasave: Door handle → `door_handle`; Drawer, Chest of drawers → `drawer`; Chair, Kitchen & dining room table → `chair_table`; Cabinetry, Cupboard, Bathroom cabinet → `cabinet_door`.
2. Filtra automatikë: jo grupe, jo vizatime, jo të mbuluara, objekti zë ≥4–15% të fotos, prerja ≥128 px.
3. **Kontroll me sy, foto për foto:** u hodhën trokitëset e derës (shumë "door handle" në Open Images janë trokitëse dekorative), dorezat e makinave, shulet, dryrat, raftet pa dyer, kuzhinat e plota, divanet dhe kolltukët.

## Test set i ngrirë
Një foto është TEST nëse `md5(emri_i_skedarit) % 5 == 0` (rregulli në `train_classifier.py`). Rregulli varet vetëm nga emri,
prandaj fotot e testit nuk lëvizin kurrë, edhe kur shtohen foto të reja. Modeli nuk i sheh gjatë trajnimit.

## Kufizimet (sinqerisht)
- Fotot publike janë kryesisht nga SHBA/Europa Perëndimore dhe shpesh mobilje antike ose dyqane; nuk ngjajnë gjithmonë me banesat tona.
- `cabinet_door` dhe `drawer` ngatërrohen lehtë (shumë komo kanë edhe dyer edhe sirtarë): 2 gabimet e testit janë pikërisht këto.
- **2026-12-08: 11 foto vetjake të para** (8 të 4 objekteve + 3 jashtë fushës), përdorur vetëm si test: 6/8 të sakta, shih [results/fotot_vetjake.md](../results/fotot_vetjake.md). Fotot nuk janë në repo (repo është publik), por te Besniku dhe te dosja e projektit. Saktësia në foto të bëra me telefon në shtëpi mund të jetë më e ulët; duhet matur (shih më poshtë).

## Fotot vetjake që mungojnë
- **Minimumi: 20 foto për objekt (80 gjithsej)**, ideal 30 (120): 10–20 në `dataset/<klasa>/vetjake/` për trajnim
  dhe **10 për objekt në një dosje të veçantë** `test_vetjake/<klasa>/` që modeli s'i sheh kurrë.
- Bëji nga kënde, drita dhe distanca të ndryshme; objekti të zërë pjesën më të madhe të fotos.
- Pastaj: `python train_classifier.py --extra-test test_vetjake` jep saktësinë e vërtetë në fotot e tua.

- **2026-12-08 (mbrëmje):** 25 foto vetjake të reja + klasa `other`. Fotot vetjake ndahen **sipas objektit** (emri `besnik_objNN_k.jpg`): trajnimi te `dataset/<klasa>/vetjake/`, testi te `test_vetjake/<klasa>/`. Asnjë foto vetjake nuk është në git (repo publik); GPS/EXIF u hoq.
