import json
state = json.load(open("/home/alacrity/.config/freebuff-desktop/state.json", encoding="utf-8"))
projects = []
for key, value in (state.get("projects") or {}).items():
    projects.append({"key": key.split("/")[-1][:16], "id": value.get("id"),
                     "name": value.get("name"), "location": value.get("location")})
print("PROJECTS " + json.dumps(projects))
