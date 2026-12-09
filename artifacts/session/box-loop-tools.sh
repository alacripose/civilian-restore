T=$(sudo -n sed -n 's/^CUA_LOOP_TOKEN=//p' /etc/agent/loop.env)
curl -s --max-time 20 -H "Authorization: Bearer $T" http://127.0.0.1:8766/v1/tools > /tmp/tools.json
python3 -c 'import json;d=json.load(open("/tmp/tools.json"));t=d["tools"];print(len(t),"tools");[print(x["name"],x.get("args")) for x in t]'
date -u +%H:%M:%S
