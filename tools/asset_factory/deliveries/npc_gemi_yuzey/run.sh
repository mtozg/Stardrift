#!/bin/bash
# kullanım: run.sh <spec_id> <oyun_adı>
cd /tmp/npcEsk/tools/asset_factory
id=$1; n=$2
python3 pipeline/model.py $id 21 > /tmp/npcy/$n.model.log 2>&1
python3 pipeline/prepare.py $id 21 > /tmp/npcy/$n.prep.log 2>&1
python3 pipeline/mobile_variant.py work/$id/r021/prepare/sd_${id}_r021.glb /tmp/npcy/yeni/npc_$n.glb std > /tmp/npcy/$n.mob.log 2>&1
mkdir -p /tmp/npcy/aged
(cd /tmp/npcw && python3 weather.py /tmp/npcy/yeni/npc_$n.glb /tmp/npcy/aged/npc_$n.glb 7 1.0 > /tmp/npcy/$n.wea.log 2>&1)
(cd /tmp && python3 /tmp/npcw/render.py /tmp/npcy/yeni/npc_$n.glb /tmp/npcy/img ${n}_yeni > /dev/null 2>&1)
(cd /tmp && python3 /tmp/npcw/render.py /tmp/npcy/aged/npc_$n.glb /tmp/npcy/img ${n}_sonra > /dev/null 2>&1)
echo DONE $n >> /tmp/npcy/progress.log
