# Cited fact resolution for physical places

**An independent proof of concept for Mireye, built by Soham Umap ([Narrator Systems](https://narrator.systems)).**

> I am not affiliated with Mireye. I read your public site and launch post, worked out a problem I think you are likely to face as you grow, and built a small working answer to it. Everything here runs on made-up sample data. Nothing comes from your systems.

## What I understand you do

Mireye gives AI agents one API and MCP server for cited facts about the physical world, such as buildings, parcels and places.

## The problem I think you face

Facts about a building come from sources that disagree: the assessor says 3 floors, a finaled permit added a fourth, a listing rounds the square footage, a seller's listing says flood zone X when FEMA says AE. An agent that just picks the first or most recent value will confidently repeat the wrong one. It needs a single answer per attribute, the citations behind it, and a warning when strong sources disagree.

## What this proof of concept does

- Ranks sources per attribute (permits for floors, FEMA for flood zone, the zoning map for zoning, the assessor for year built).
- Decays each claim's weight with age (half-life of 5 years), so a recent permit outweighs an old roll.
- Merges claims that agree, including numbers within 3% for area, and returns the winning value with every supporting citation.
- Reports a confidence score and flags a conflict when the runner-up has enough weight that an agent should hedge or check.

## How it works

```mermaid
flowchart TD
    C[Claims from assessor, permits, FEMA, zoning map, listings] --> A[Group by attribute]
    A --> W[Weight = source authority for this attribute x age decay]
    W --> M[Merge agreeing values, numeric tolerance]
    M --> R[Rank value groups by total weight]
    R --> V[Winning value + all its citations]
    R --> K{Runner-up exists?}
    K -->|no| OK[Confidence 1.0]
    K -->|yes| F{Winner share < 0.7?}
    F -->|yes| FL[Flag conflict for the agent]
    F -->|no| NT[Note the disagreement]
```

## Architecture

```mermaid
flowchart LR
    S1[(County records)] --> ING[Claim ingest]
    S2[(Permits)] --> ING
    S3[(FEMA, zoning)] --> ING
    S4[(Listings)] --> ING
    ING --> RES[resolver.resolve]
    RES --> API[Facts API / MCP tool]
    API --> AG[AI agents]
```

## Run it

Needs Python 3.10 or newer. No other packages are needed except `pytest` for the tests.

```bash
python3 demo.py          # runs the end-to-end demo on the sample data
python3 -m pytest -q     # runs the tests (4 passed)
```

## Demo output

```text
1450 Example Ave: resolved facts

year_built  = 1962   confidence 0.73
              cite: county_assessor (2025-07-01): APN 004-221-17, assessor roll 2025
              disagrees: 1965 from listing
floors      = 4      confidence 0.69  !! CONFLICT, check before relying
              cite: permit (2025-11-02): permit BLD-2025-04417 (vertical addition, finaled)
              cite: listing (2026-09-14): listing #91002
              disagrees: 3 from county_assessor
sqft        = 18400  confidence 1.00
              cite: county_assessor (2025-07-01): APN 004-221-17
              cite: listing (2026-09-14): listing #91002
zoning      = C-2    confidence 0.80
              cite: zoning_map (2026-01-15): city zoning map rev. 2026-01
              disagrees: C-1 from county_assessor
flood_zone  = AE     confidence 0.70  !! CONFLICT, check before relying
              cite: fema (2024-06-30): FIRM panel 06075C0120H
              disagrees: X from listing
```

## What's in the repo

| File | What it does |
|---|---|
| `resolver.py` | Authority table, age decay, merging and conflict flags |
| `data/claims.json` | Eleven mock claims about one building |
| `demo.py` | Resolves five attributes with citations |
| `tests/` | Tests for authority, tolerance and conflict flags |

## What I inferred, and the limits

I inferred this from Mireye's public description of cited facts for AI agents. The address, parcel and permit numbers are invented, and the authority weights are my guesses, not anything from your data.

This is a starting point, sized to show the approach in an afternoon's read, not a finished product. In a real engagement I would build it against your actual stack, data and edge cases.

## Work with me

I'm Soham Umap, founder of [Narrator Systems](https://narrator.systems). I build practical AI agents and automation, and I'd be glad to take this further with your team, whether that means hardening this idea, building something adjacent, or a written review of where your product could improve.

- Website: [narrator.systems](https://narrator.systems)
- GitHub: [@Sohamumap](https://github.com/Sohamumap)
