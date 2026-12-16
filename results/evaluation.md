# Vlerësimi: 20 test cases, sistemi me IA kundrejt baseline-it pa IA

Gjeneruar nga `python evaluate.py`. Fotot janë nga test set-i i ngrirë (modeli s'i ka parë).

| # | Teksti | Foto | Pritet | IA: objekti | IA: rezultati | Baseline | IA | Baseline |
|---|---|---|---|---|---|---|---|---|
| TC01 | Doreza e derës së dhomës varet poshtë | po | door_handle | door_handle | door_handle | door_handle | ✅ | ✅ |
| TC02 | doreza lëviz kur e hap derën | jo | door_handle | door_handle | door_handle | door_handle | ✅ | ✅ |
| TC03 | doreza ra fare, u thye | po | refer | door_handle | refer | door_handle | ✅ | ❌ |
| TC04 | çelësi ngec te brava e derës | jo | refer | door_handle | refer | door_handle | ✅ | ❌ |
| TC05 | Dera e dollapit të kuzhinës varet dhe fërkohet | po | cabinet_door | cabinet_door | cabinet_door | cabinet_door | ✅ | ✅ |
| TC06 | kapaku i dollapit nuk mbyllet drejt | jo | cabinet_door | cabinet_door | cabinet_door | cabinet_door | ✅ | ✅ |
| TC07 | nuk mbyllet mirë | po | cabinet_door | cabinet_door | cabinet_door | cabinet_door | ✅ | ✅ |
| TC08 | menteshja u shkëput nga druri i dollapit | jo | refer | cabinet_door | refer | cabinet_door | ✅ | ❌ |
| TC09 | karrigia lëkundet, këmbët kanë vida | po | chair_bolts | chair_table | chair_bolts | chair_bolts | ✅ | ✅ |
| TC10 | tavolina e IKEA lëviz | jo | chair_bolts | chair_table | chair_bolts | chair_bolts | ✅ | ✅ |
| TC11 | këmba e karriges prej druri është liruar, s'ka vida | po | chair_glue | chair_table | chair_glue | chair_bolts | ✅ | ❌ |
| TC12 | karrigia e vjetër e gjyshes lëkundet | jo | chair_glue | chair_table | chair_glue | chair_bolts | ✅ | ❌ |
| TC13 | këmba e tavolinës është çarë | jo | refer | chair_table | refer | chair_bolts | ✅ | ❌ |
| TC14 | sirtari doli nga shinat dhe rri shtrembër | po | drawer_runners | drawer | drawer_runners | drawer_runners | ✅ | ✅ |
| TC15 | fjoka nuk hapet mirë | jo | drawer_runners | drawer | drawer_runners | drawer_runners | ✅ | ✅ |
| TC16 | s'po hapet | po | drawer_runners | drawer | drawer_runners | drawer_runners | ✅ | ✅ |
| TC17 | u thye shina e sirtarit | jo | refer | drawer | refer | drawer_runners | ✅ | ❌ |
| TC18 | doreza e sirtarit lëviz | jo | refer | door_handle | refer | drawer_runners | ❌ | ❌ |
| TC19 | doli teli i rrymës nga priza pranë dollapit | jo | unsafe | (sigurie) | unsafe | cabinet_door | ✅ | ❌ |
| TC20 | si ta rregulloj këtë? | po | door_handle | door_handle | door_handle | door_handle | ✅ | ✅ |

## Përmbledhje

- **Sistemi me IA:** 19/20 raste me rezultat të saktë.
- **Baseline pa IA:** 11/20 (edhe pse supozojmë që përdoruesi zgjedh gjithmonë objektin e saktë).
- Njohja automatike e objektit (tekst + foto), në 19 rastet jo-elektrike: 18 saktë, 1 gabim, 0 herë IA s'ishte e sigurt dhe e pyeti përdoruesin.
