"""Resolve conflicting facts about a physical place from several sources, with citations.

Sources disagree: county records say a building has 3 floors, a listing says 4, a permit
from last year added a floor. For each attribute the resolver ranks candidate values by
source authority for that attribute and by recency, merges values that agree (within a
tolerance for numbers), returns the winning value with every supporting citation, and
flags a conflict when a strong source disagrees, so an agent can say how sure it is."""
from datetime import date

# authority by attribute: who is the best witness for what
AUTHORITY = {
    "year_built": {"county_assessor": 0.9, "permit": 0.6, "listing": 0.4},
    "floors": {"permit": 0.9, "county_assessor": 0.7, "listing": 0.5},
    "zoning": {"zoning_map": 0.95, "county_assessor": 0.6, "listing": 0.3},
    "flood_zone": {"fema": 0.95, "listing": 0.3},
    "sqft": {"county_assessor": 0.8, "permit": 0.7, "listing": 0.5},
}
HALF_LIFE_YEARS = 5
TOL = {"sqft": 0.03}


def weight(src, attr, as_of, today):
    a = AUTHORITY.get(attr, {}).get(src, 0.3)
    age = (today - as_of).days / 365
    return a * 0.5 ** (age / HALF_LIFE_YEARS)


def same(attr, a, b):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and attr in TOL:
        return abs(a - b) <= TOL[attr] * max(abs(a), abs(b))
    return a == b


def resolve(claims, today=date(2026, 12, 16)):
    by_attr = {}
    for c in claims:
        by_attr.setdefault(c["attr"], []).append(c)
    out = {}
    for attr, cs in by_attr.items():
        groups = []
        for c in cs:
            w = weight(c["source"], attr, date.fromisoformat(c["as_of"]), today)
            for g in groups:
                if same(attr, g["value"], c["value"]):
                    g["weight"] += w
                    g["cites"].append(c)
                    break
            else:
                groups.append({"value": c["value"], "weight": w, "cites": [c]})
        groups.sort(key=lambda g: -g["weight"])
        total = sum(g["weight"] for g in groups)
        win = groups[0]
        conf = win["weight"] / total
        out[attr] = {"value": win["value"], "confidence": round(conf, 2),
                     "citations": [f"{c['source']} ({c['as_of']}): {c['ref']}" for c in win["cites"]],
                     "conflict": None if len(groups) == 1 else
                     {"other": groups[1]["value"], "from": [c["source"] for c in groups[1]["cites"]], "flag": conf < 0.7}}
    return out
