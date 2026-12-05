#!/bin/bash
cd /tmp/npcw
for n in akbaba kargo korvet kurt kurye madenci tanker yagmaci leader; do
  python3 weather.py in/npc_$n.glb out/npc_$n.glb 7 1.0 >> batch.log 2>&1
  (cd /tmp && python3 /tmp/npcw/render.py /tmp/npcw/in/npc_$n.glb /tmp/npcw/img ${n}_once >> /tmp/npcw/batch.log 2>&1)
  (cd /tmp && python3 /tmp/npcw/render.py /tmp/npcw/out/npc_$n.glb /tmp/npcw/img ${n}_sonra >> /tmp/npcw/batch.log 2>&1)
done
echo BATCH_DONE >> batch.log
