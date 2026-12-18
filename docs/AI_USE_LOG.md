# AI Use Log

Ky projekt u ndërtua me ndihmën e Claude (Anthropic) si asistent programimi. Këtu shënohet çka bëri IA-ja,
çka bëra unë (Besnik Zeqiri) dhe si u kontrollua rezultati.

| Data | Çka bëri IA-ja | Çka bëra unë / si u kontrollua |
|---|---|---|
| 2026-10-28 | Draft i parë i skenarëve (`scenarios.json`): veprime, parakushte, rregulla sigurie | Zgjodha objektet; skenarët u shënuan "DRAFT" derisa të verifikohen me burime |
| 2026-11-05 | Kodi i parë: Streamlit, BFS/A* (`planner.py`), TF-IDF (`text_recognizer.py`), testet | Zgjodha veçoritë (Tips, Kategoritë, Mjetet); testet automatike kontrollojnë planifikuesin |
| 2026-11-17 | Vision LLM, agregimi, RAG për manualet, TTS sipas komenteve të profesorit | Komentet e profesorit i solla unë; pjesët me API key janë opsionale |
| 2026-11-25 | Asistenti me zë (Edge TTS, Google STT) | Zgjodha zërin mashkullor dhe që zëri ndizet vetëm nga përdoruesi |
| 2026-12-02 | Dataset 263 foto publike (Open Images), trajnimi i MobileNetV3, baseline, 20 test cases | Kontrollova fotot; vendosa vetëm shqip + emrat maqedonas në kllapa |
| 2026-12-08 | Pyetjet e kontrollit, kërkimi multimedial, iFixit, klasa "other", ndarja e fotove sipas objektit | Bëra 36 foto vetjake (17 trajnim, 19 test); vendosa që priza të ketë vetëm vidën e kapakut |
| 2026-12-16 | Grad-CAM dhe fjalët e TF-IDF te "Pse mendova kështu?", skenari i karriges së zyrës | Provova demon me fotot e mia |
| 2026-12-18 | **Dëshmia e hapave** (`knowledge/evidence.json`, `evidence.py`, `tests/test_evidence.py`): IA-ja lexoi burimet (Blum, IKEA, Wickes, B&Q, Homes & Gardens, DC Iron, iFixit), propozoi për çdo hap burimin, vendin dhe një citim të shkurtër, ose e shënoi si shtesë tonën me arsye | **Unë e aprovoj çdo lidhje.** Citimet u nxorën nga faqet me një mjet që i lexon dhe i përmbledh ato, prandaj duhen kontrolluar me sy në faqen origjinale para dorëzimit (ushtrimi në `docs/verifikimi_me_manualet.md`). IA-ja nuk shtoi hapa të rinj; vetëm i lidhi hapat ekzistues me burime |
| 2026-12-18 | Pyetjet me foto (vizatimet SVG), skenari i sirtarit me sfera nga fleta e KV, kufijtë e parmakut, emrat shqip të mjeteve të iFixit | Vendimi për parmakun (vetëm vidat e kapëseve) është imi; vizatimet duhen kontrolluar me sy në aplikacion |

## Rregullat që ndoqa
- IA-ja nuk vendos vetë për sigurinë: çdo rregull sigurie (rryma, xhami, gazi) e kam aprovuar unë.
- Asnjë tekst nga burimet me të drejta autori nuk kopjohet, përveç citimeve nën 25 fjalë me link (testi `test_link_only_quotes_are_short_and_present`).
- Fotot e mia nuk janë në GitHub, sepse repo është publik dhe fotot tregojnë shtëpinë time.
