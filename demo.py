import json
from resolver import resolve
facts = resolve(json.load(open("data/claims.json")))
print("1450 Example Ave: resolved facts\n")
for attr, f in facts.items():
    flag = "  !! CONFLICT, check before relying" if f["conflict"] and f["conflict"]["flag"] else ""
    print(f"{attr:11} = {f['value']!s:6} confidence {f['confidence']:.2f}{flag}")
    for c in f["citations"]:
        print(f"{'':14}cite: {c}")
    if f["conflict"]:
        print(f"{'':14}disagrees: {f['conflict']['other']} from {', '.join(f['conflict']['from'])}")
