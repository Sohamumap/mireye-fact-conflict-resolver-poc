import json
from datetime import date
from resolver import resolve
F = resolve(json.load(open("data/claims.json")))

def test_permit_beats_assessor_for_floors():
    assert F["floors"]["value"] == 4 and len(F["floors"]["citations"]) == 2

def test_numeric_tolerance_merges_sqft():
    assert F["sqft"]["conflict"] is None and F["sqft"]["confidence"] == 1.0

def test_authoritative_source_wins_flood_zone():
    assert F["flood_zone"]["value"] == "AE" and F["flood_zone"]["conflict"]["other"] == "X"

def test_close_call_is_flagged():
    claims = [{"attr": "floors", "value": 2, "source": "permit", "as_of": "2026-01-01", "ref": "a"},
              {"attr": "floors", "value": 3, "source": "county_assessor", "as_of": "2026-06-01", "ref": "b"}]
    assert resolve(claims, today=date(2026, 12, 1))["floors"]["conflict"]["flag"]
