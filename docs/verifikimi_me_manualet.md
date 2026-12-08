# Verifikimi i hapave me udhëzimet e prodhuesve

Data: 2026-12-02. Për çdo skenar, hapat e planit A* u krahasuan me një udhëzim të publikuar.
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
- Skenari `wall_shelf` (raft në mur) nuk është ndër 4 objektet e projektit dhe nuk u verifikua.

## Shtesë 2026-12-08: burime për skenarët e rinj (ende PA u krahasuar hap pas hapi)
| Skenari | Burimi | Statusi |
|---|---|---|
| `railing_loose` (parmak xhami) | [DC Iron: Glass Clamp Installation Guide (PDF)](https://www.dciron.co.uk/cdn/shop/files/Glass_Clamp_Installation_Guide.pdf) | ❓ për t'u krahasuar |
| `socket_cover` (kapaku i prizës) | [iFixit: Electric Outlet Cover Replacement](https://www.ifixit.com/Guide/Electric+Outlet+Cover+Replacement/139009), [Homes & Gardens: fix loose outlets](https://www.homesandgardens.com/solved/how-to-fix-loose-outlets) | ❓ për t'u krahasuar |
| `wall_shelf` (raft në mur) | [B&Q: how to fit wall plugs](https://www.diy.com/ideas-advice/how-to-fit-wall-plugs/CC_npcart_400142.art), [Wickes: put up a shelf](https://www.wickes.co.uk/how-to-guides/decorating/put-up-a-shelf) | ❓ për t'u krahasuar |

Ushtrim i mirë për Besnikun: hap secilin burim dhe plotëso tabelën "Hapi ynë / Çka thotë udhëzimi / Vlerësim", si më lart.
