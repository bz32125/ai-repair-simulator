# Verifikimi i hapave me udhëzimet e prodhuesve

Data: 2026-12-02, plotësuar 2026-12-18. **Tani tabelat jetojnë te `knowledge/evidence.json`**: aplikacioni e lexon atë dhe ia tregon përdoruesit burimin poshtë çdo hapi; `python evidence.py` jep mbulimin (45 nga 73 hapa të planit kanë burim). Për çdo skenar, hapat e planit A* u krahasuan me një udhëzim të publikuar.
Shënim i sinqertë: nuk gjetëm udhëzim prodhuesi për çdo hap. Ku burimi është shitës (retailer)
ose ku hapi s'përmendet fare, e themi qartë. Faqet u lexuan më 2026-12-02.

Legjenda: ✅ përputhet · ⚠️ përputhet pjesërisht / mungon një hap · ❓ pa burim prodhuesi

## 1. Doreza e derës (`door_handle`)
Burime: [Handles4U – How to fit levers on rose](https://www.handles4u.co.uk/how_to/fit_levers_on_rose) (shitës, jo prodhues);
[Concealed Lever On Rose – Fitting Guide](https://graceandgloryhome.co.uk/wp-content/uploads/2025/01/Concealed_Lever_On_Rose_-_Fitting_Guide.pdf) (udhëzim montimi, prodhuesi i paqartë).

| Hapi ynë | Çka thotë burimi | Vlerësim |
|---|---|---|
| Hiq rozetën | "Remove outer rose and slide carefully off … to view fixing holes" | ✅ |
| Mbaji dorezat drejt | "Ensure the handles are straight on both sides of the door" | ✅ |
| Shtrëngo vidat e rozetës | "Tighten bolts ensuring threads do not cross. Replace the roses." | ✅ |
| (mungon te ne) | Doreza mbahet te boshti (spindle) me një vidë të vogël Imbus (grub screw): "tighten the grub screw into the spindle using the Allen key" | ✅ u shtua (`tighten_grub_screw`) |
| Godite me çekiç (i ndaluar) | Asnjë burim s'e përmend; mbetet hap i ndaluar | ✅ |

## 2. Dera e dollapit (`cabinet_door`)
Burim prodhuesi: Blum, *Straight Arm Hinge Adjustments* (© 2021 Blum, Inc.)
[PDF](https://cdn.shopify.com/s/files/1/0709/8495/8225/files/Blum_Straight_Arm_Hinge_Adjustments.pdf);
faqja [Blum CLIP top – assembly](https://www.blum.com/gb/en/products/hingesystems/clip-top/assembly/).

| Hapi ynë | Çka thotë Blum | Vlerësim |
|---|---|---|
| Shtrëngo vidat e pllakës | "On non-cam mounting plates, loosen screws, adjust door and retighten screws" | ✅ |
| Vida anësore | "Rotate front screw to increase or decrease door overlay (±2 mm)" | ✅ |
| Lartësia te pllaka | "Rotate cam screw on mounting plate to adjust door position (±2 mm)" | ✅ |
| (mungon te ne) | Thellësia: "Rotate rear spiral tech cam screw to adjust door gap (+3 mm, -2 mm)" | ✅ u shtua (`adjust_depth`) |
| Mos e hiq menteshën plotësisht | Blum: dera hiqet me levën nën krah, pa vida ("Release the lever under the hinge arm") | ✅ |

## 3. Karrige/tavolinë me bulona (`chair_bolts`)
Burim prodhuesi: IKEA, [Wobbly furniture](https://www.ikea.com/nl/en/circular/repair/wobbly-furniture-pub174a5140/) dhe
[Repairing a wooden chair](https://www.ikea.com/nl/en/circular/repair/repairing-a-wooden-chair-pub2ef45fd0).

| Hapi ynë | Çka thotë IKEA | Vlerësim |
|---|---|---|
| Merr çelësin Imbus | "Get your allen keys or, if necessary, a screwdriver" | ✅ |
| Shtrëngo çdo bulon | "tighten any and all joints you see" ("righty tighty, lefty loosey") | ✅ |
| Ktheje përmbys | IKEA s'e përmend (është shtesë e jona për rehati) | ❓ |
| Provoje në çdo cep | "carefully check each leg … to find out which one is causing the wobble" | ✅ |
| (mungon te ne) | Nëse prapë lëkundet: mbrojtëse dyshemeje (floor protectors) për ta niveluar | ✅ u shtua te hapi i provës (`test_chair`) |

## 4. Karrige druri e ngjitur (`chair_glue`)
Burim prodhuesi: Gorilla Glue, [How long should I clamp wood glue?](https://gorillatough.com/pro-tips/how-long-should-i-clamp-wood-glue).

| Hapi ynë | Çka thotë Gorilla | Vlerësim |
|---|---|---|
| Shtrëngoje nyjën (clamp) | Kohë shtrëngimi "20-30 minutes"; për punë të rënda "clamping up to 24 hours could be necessary" | ✅ |
| Prit (shpesh 24 orë) para se të ulesh | Përputhet me "full cure time (24 hours)" | ✅ |
| Gërvisht ngjitësin e vjetër | Gorilla s'e përmend; IKEA po ashtu jo | ❓ (praktikë e njohur zdrukthtarie, pa burim prodhuesi) |

## 5. Sirtari jashtë shinave (`drawer_runners`)
Burim prodhuesi kuzhinash: Wren Kitchens, [Drawer removal guide](https://static.wrenkitchens.com/pdf/assembly_guides/drawer_removal_guide.pdf).
Hettich (prodhues shinash FR) e përshkruan vetëm përgjithësisht ("straightforward drawer removal").

| Hapi ynë | Çka thotë udhëzimi | Vlerësim |
|---|---|---|
| Nxirre duke ngritur pjesën e përparme | "Pull out the drawer until the runners are at full maximum extension" → "lift the front of the drawer" | ✅ |
| Vendos rrotat në shina | "making sure that the groove of the drawer sides and the runner mechanism are aligned" | ✅ |
| Shtyje brenda ngadalë | "Push the drawer back into the Unit" | ✅ |
| Zbraze sirtarin | S'përmendet (shtesë sigurie e jona) | ❓ |

## Përfundimi
- 14 hapa përputhen me burim, 3 hapa janë shtesa tonat pa burim prodhuesi (ktheje përmbys, gërvisht ngjitësin, zbraze sirtarin), dhe 3 hapa që mungonin (vida Imbus e dorezës, thellësia e menteshës, mbrojtëse dyshemeje) **u shtuan** në `scenarios.json`, me fushën `source` që tregon burimin.
- Asnjë hap i planit nuk bie ndesh me udhëzimet. Hapat e ndaluar (çekiçi, heqja e menteshës, ulja para se të thahet ngjitësi) mbeten të ndaluar.
- Manuali `manuals/ikea_malm_403.604.65_sample.md` është shembull testi, JO dokument zyrtar i IKEA-s; nuk u përdor si dëshmi.
- Skenari `wall_shelf` (raft në mur) nuk ka klasë fotoje (arrihet vetëm me tekst); u verifikua më 2026-12-18 (shih më poshtë).

## 6. Parmaku i xhamit i liruar (`railing_loose`), verifikuar 2026-12-18
Burim: [DC Iron – Glass Clamp Installation Guide (PDF)](https://www.dciron.co.uk/cdn/shop/files/Glass_Clamp_Installation_Guide.pdf). Udhëzimi është për **montim të ri**, jo për riparim.

| Hapi ynë | Çka thotë burimi | Vlerësim |
|---|---|---|
| Merr çelësin Imbus | "A set of hex bits or allen keys" | ✅ |
| Kontrollo xhamin për çarje | S'e përmend | ❓ shtesë sigurie e jona |
| Gjej kapësen që lëviz | S'e përmend (është montim, jo diagnozë) | ❓ shtesë e jona |
| Dikush e mban xhamin | Xhami mbahet "temporarily supported in the desired position" gjatë montimit | ⚠️ pjesërisht |
| Shtrëngo pak nga pak, në kryq | "Tighten with a hex head bit or allen key." S'jep rend as forcë shtrëngimi | ⚠️ pjesërisht ("në kryq" është e jona) |
| Provoje duke e shtyrë | S'e përmend | ❓ shtesë e jona |

## 7. Vida e kapakut të prizës (`socket_cover`), verifikuar 2026-12-18
Burime: [Homes & Gardens – How to fix loose outlets](https://www.homesandgardens.com/solved/how-to-fix-loose-outlets) (me elektricistin Donald Skelly);
[iFixit – Electric Outlet Cover Replacement](https://www.ifixit.com/Guide/Electric+Outlet+Cover+Replacement/139009) (CC BY-NC-SA).

| Hapi ynë | Çka thotë burimi | Vlerësim |
|---|---|---|
| Fik siguresën | "You should always switch the breaker off for that circuit and test to verify it is off." | ✅ |
| Kontrollo me tester pa kontakt | E njëjta fjali; artikulli rekomandon edhe tester tensioni | ✅ |
| Shiko për plasaritje / djegie | S'e përmend asnjëri | ❓ shtesë sigurie e jona |
| Merr kaçavidën | iFixit hapi 2: kaçavidë e sheshtë për vidën e kapakut (parafrazë) | ✅ |
| Shtrëngo vetëm vidën, lehtë | "Use the flathead screwdriver to tighten the face plate back on." + "it's easy to over tighten" | ✅ |
| Ndize dhe provoje | "Once back in place, switch on the power and test the outlet to make sure it's working." | ✅ |

Shënim: iFixit e quan rrymën të rrezikshme edhe me kapak të hequr; ne nuk e lejojmë heqjen e kapakut fare. Skelly: nëse kutia e prizës është e lirë, "calling in a professional" (te ne: elektricisti).

## 8. Rafti në mur (`wall_shelf`), verifikuar 2026-12-18
Burime: [Wickes – Put up a shelf](https://www.wickes.co.uk/how-to-guides/decorating/put-up-a-shelf), [B&Q – How to fit wall plugs](https://www.diy.com/ideas-advice/how-to-fit-wall-plugs/CC_npcart_400142.art).

| Hapi ynë | Çka thotë burimi | Vlerësim |
|---|---|---|
| Merr detektorin | B&Q: "always use a detector to check there are no cables or pipes behind the area" | ✅ |
| Kontrollo murin | Wickes 4: "scan over your wall with a stud detector" | ✅ |
| Merr nivelën | Wickes 2: "use a spirit level to make sure all these points line up" | ✅ |
| Shëno vrimat me laps | Wickes 3: "Use a pencil to indicate where you'll need to drill your holes." | ✅ |
| Shpuese me majë për mur | B&Q: "For brick walls, always use a masonry drill bit." | ✅ |
| Shpo vrimat | Wickes 5: "hold the drill straight and secure" | ✅ |
| Fut tiplat | Wickes 6: "Insert your wall plugs into the drilled holes." | ✅ |
| Vidhos mbajtëset | Wickes 6: "insert the screws, and tighten up with a screwdriver or drill" | ✅ |
| Vendos raftin | Wickes 7: "Place your shelf onto the brackets" | ✅ |
| Kontrollo me nivelë | Wickes 7: "final check with the spirit level to make sure your shelf lays flat" | ✅ |

## 9. Sirtari me shina me sfera (`drawer_ballbearing`), i ri 2026-12-18
Burime: [KV 8417 Self-Close Drawer Slides (PDF)](https://cdn.shopify.com/s/files/1/0692/2154/8145/files/310141.pdf) (prodhues shinash);
[Hunker – How to remove a drawer with metal slides](https://www.hunker.com/12002646/how-to-remove-a-drawer-with-metal-slides/).

| Hapi ynë | Çka thotë burimi | Vlerësim |
|---|---|---|
| Tërhiqe deri sa të ndalet | Hunker: "Search for a lever or push tab on the movable slide" | ⚠️ pjesërisht |
| Shtyp levat në të dyja anët | KV: "Separate the slide members by depressing the disconnect lever." | ✅ ("njëra lart, tjetra poshtë" është vëzhgim yni) |
| Zbraze sirtarin | KV: "Remove the contents from the drawer and remove it from the cabinet." | ✅ |
| Mbaji levat dhe nxirre | Hunker: "raise the levers while pulling the drawer from the cabinet" | ✅ |
| Kafazi i sferave përpara | KV: "Move the ball retainer to the front of the cabinet member." | ✅ |
| Vendosi shinat drejt | S'e përshkruajnë | ❓ shtesë e jona |
| Shtyje deri sa të mbyllet | KV: "carefully pushing the drawer until it is closed." | ✅ |

## Manuali i prodhuesit për çdo problem (2026-12-19)
Profesori këshilloi që çdo problem të lidhet me një manual të vërtetë. Çdo skenar tani ka një manual prodhuesi; aplikacioni e tregon si buton "📘 Manuali i prodhuesit" mbi hapat. Është manual **tipik** për atë lloj objekti: përdoruesi me markë tjetër ngarkon manualin e vet te tab-i 📘 Manualet.

| Skenari | Manuali | Prodhuesi |
|---|---|---|
| `door_handle` | [Frelan – Lever on rose fitting instructions (PDF)](https://info.frelanhardware.co.uk/hubfs/lever-on-rose-fittting-instructions.pdf) | Frelan Hardware (prodhues dorezash) |
| `cabinet_door` | [Blum – Straight Arm Hinge Adjustments (PDF)](https://cdn.shopify.com/s/files/1/0709/8495/8225/files/Blum_Straight_Arm_Hinge_Adjustments.pdf) | Blum (prodhues) |
| `wall_shelf` | [fischer – DuoPower universal plug, product sheet (PDF, 03/2023)](https://electrical4less.co.uk/wp-content/uploads/2024/07/VKU_DUOPOWER_EN-1.pdf) | fischerwerke GmbH & Co. KG (prodhues tiplash) |
| `chair_bolts` | [IKEA – Wobbly furniture](https://www.ikea.com/nl/en/circular/repair/wobbly-furniture-pub174a5140/) | IKEA (prodhues) |
| `chair_glue` | [Gorilla – How long should I clamp wood glue?](https://gorillatough.com/pro-tips/how-long-should-i-clamp-wood-glue) | Gorilla Glue (prodhues) |
| `drawer_runners` | [Wren Kitchens – Drawer removal guide (PDF)](https://static.wrenkitchens.com/pdf/assembly_guides/drawer_removal_guide.pdf) | Wren Kitchens (prodhues kuzhinash) |
| `drawer_ballbearing` | [KV 8417 Self-Close Drawer Slides – installation sheet (PDF)](https://cdn.shopify.com/s/files/1/0692/2154/8145/files/310141.pdf) | KV / Knape & Vogt (prodhues shinash) |
| `railing_loose` | [Viewrail – Glass Clip Installation Instructions V12 (PDF)](https://www.viewrail.com/wp-content/uploads/2025/09/Glass-Clip-Installation-Instructions-V12.pdf) | Viewrail (prodhues parmakësh) |
| `socket_cover` | [Hager – 16A universal socket (Dream), installation manual (PDF)](https://assets.hager.com/step-content/P/HA_50253863/Document/std.lang.all/shark006%2016A_Universal_Socket_DREAM.pdf) | Hager (prodhues prizash) |
| `office_chair` | [IKEA – MARKUS office chair, assembly instructions AA-2499287 (PDF)](https://www.ikea.com/es/ca/assembly_instructions/markus-cadira-treball-vissle-gris-fosc__AA-2499287-2-2.pdf) | IKEA (prodhues) |

Shënime: IKEA MARKUS është udhëzim me figura; teksti i vetëm thotë që cilindri i gazit ndërrohet ose riparohet vetëm nga personel i kualifikuar (kjo mbështet hapin tonë të ndaluar "hape cilindrin"). Hager thotë që priza instalohet vetëm nga elektricist i kualifikuar, prandaj ne lejojmë vetëm vidën e kapakut. PDF-ja e fischer është kopja zyrtare e hostuar te një shitës.

## Mbulimi (2026-12-18)
45 nga 73 hapa të planit kanë burim (5 pjesërisht), 28 janë shtesa tonat. 25 nga 45 vijnë nga manuale prodhuesish (2026-12-19). Skenari më i dobët është `chair_glue` (2/9): hapat e ngjitjes janë praktikë zdrukthtarie pa burim prodhuesi.

## Historiku: burimet e shtuara më 2026-12-08 (tani të verifikuara, shih 6–8)
| Skenari | Burimi | Statusi |
|---|---|---|
| `railing_loose` (parmak xhami) | [DC Iron: Glass Clamp Installation Guide (PDF)](https://www.dciron.co.uk/cdn/shop/files/Glass_Clamp_Installation_Guide.pdf) | ✅ u krahasua (2026-12-18) |
| `socket_cover` (kapaku i prizës) | [iFixit: Electric Outlet Cover Replacement](https://www.ifixit.com/Guide/Electric+Outlet+Cover+Replacement/139009), [Homes & Gardens: fix loose outlets](https://www.homesandgardens.com/solved/how-to-fix-loose-outlets) | ✅ u krahasua (2026-12-18) |
| `wall_shelf` (raft në mur) | [B&Q: how to fit wall plugs](https://www.diy.com/ideas-advice/how-to-fit-wall-plugs/CC_npcart_400142.art), [Wickes: put up a shelf](https://www.wickes.co.uk/how-to-guides/decorating/put-up-a-shelf) | ✅ u krahasua (2026-12-18) |

Ushtrim për Besnikun: hap Wickes dhe kontrollo vetë 2–3 citime nga tabela 8. A janë fjalët njësoj si në faqe?
