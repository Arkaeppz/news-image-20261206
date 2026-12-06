# stories.py — news-image-20261206, v2 ("Sunday Record")
# All story data for the v2 front page: Sunday 6 December 2026.
# Every fact below was verified against wire reporting on 2026-12-06
# (see ~/workspace/goals/make-fun-bounty-entries/files/ni06-v2-brief.md).
# counts() at the bottom is the single source of truth for the tallies
# the page prints — the masthead and footer can never disagree with it.

DAY_LINE = "Sunday 6 December 2026"
PAPER_NAME = "THE SUNDAY RECORD"
PAPER_SUB = "30 stories \u00b7 14 reported in full \u00b7 All times UTC"

# ---------------------------------------------------------------- heroes
# scene: key into draw.SCENES. brief: 3 lines, 5-8 hard facts.
# why: boxed WHY IT MATTERS, heroes only.

HEROES = [
    {
        "n": 1,
        "region": "MIDEAST",
        "topic": "SHIPPING",
        "scene": "hormuz",
        "headline": "Iran says five tankers are burning east of Hormuz",
        "brief": (
            "The IRGC said on Saturday evening that five \u201cviolating\u201d oil tankers "
            "exploded and caught fire during ship-to-ship transfers east of the "
            "strait, their GPS switched off. UKMTO logged four incidents off the "
            "Emirates in two days \u2014 one tanker hit by a projectile, its fire put "
            "out and crew safe. No maritime authority has confirmed Tehran\u2019s "
            "count; the strait has been shut since February."
        ),
        "why": (
            "The world\u2019s oil chokepoint is already closed \u2014 and the fight "
            "is widening: a US F-16 went down off Oman on Friday, its pilot "
            "rescued, Washington probing friendly fire."
        ),
        "sources": "Al Jazeera \u00b7 IRGC \u00b7 UKMTO",
    },
    {
        "n": 2,
        "region": "AFRICA",
        "topic": "ELECTIONS",
        "scene": "gambia",
        "headline": "Gambia counts marbles, result tonight",
        "brief": (
            "Gambians voted Saturday by dropping marbles into drums \u2014 "
            "1.15m voters, 1,773 stations. Barrow seeks a third term; "
            "the result is due tonight."
        ),
        "why": (
            "A third Barrow term extends the rule of the man who ended the "
            "Jammeh era in 2017 \u2014 decided in one night of counting."
        ),
        "sources": "AP \u00b7 IEC \u00b7 Reuters",
    },
    {
        "n": 3,
        "region": "MIDEAST",
        "topic": "POLITICS",
        "scene": "eisenkot",
        "headline": "Eisenkot\u2019s mandate runs out at midnight",
        "brief": (
            "Eisenkot must tell Herzog by midnight that he has a government. "
            "His bloc: 48 seats, 13 short of 61; Netanyahu\u2019s: 53 \u2014 and "
            "he stays caretaker PM."
        ),
        "why": (
            "If he fails, Herzog can hand the mandate to another lawmaker \u2014 "
            "most likely Netanyahu, the man October\u2019s election was fought "
            "to remove."
        ),
        "sources": "AP \u00b7 Jerusalem Post",
    },
]

# ----------------------------------------------------------------- cards
# 11 cards + the map cell fill the 4x3 grid under the heroes.

CARDS = [
    {
        "n": 4, "region": "MIDEAST", "topic": "WAR", "scene": "riyadh",
        "headline": "Riyadh downs a Houthi missile for a third straight night",
        "brief": (
            "Riyadh\u2019s defences downed a Houthi ballistic missile early "
            "on Saturday and a drone; Houthi fire hit the Farasan pier."
        ),
        "sources": "Reuters \u00b7 Saudi Press Agency",
    },
    {
        "n": 5, "region": "MIDEAST", "topic": "AID", "scene": "gaza",
        "headline": "Storm floods Gaza\u2019s tents as winter closes in",
        "brief": (
            "A storm flooded or damaged 103,000+ tents, leaving 36,000 "
            "families \u2014 220,000 people \u2014 exposed as temperatures fall."
        ),
        "sources": "Al Jazeera \u00b7 UN OCHA",
    },
    {
        "n": 6, "region": "ASIA", "topic": "MINING", "scene": "reko",
        "headline": "Reko Diq siege ends: eight hostages dead",
        "brief": (
            "The eight killed: one Australian, two South Africans, five "
            "Pakistanis. All seven attackers dead; 1,000+ workers evacuated."
        ),
        "sources": "AP \u00b7 Barrick",
    },
    {
        "n": 7, "region": "BRITAIN", "topic": "INTELLIGENCE", "scene": "mi6",
        "headline": "MI6 chief: 600,000 Russian troops killed in Ukraine",
        "brief": (
            "Metreweli at Doha, Saturday: 600,000+ Russian troops killed, "
            "1.6m casualties in all, 50,000 lost monthly \u2014 for 0.3% of "
            "Ukraine this year."
        ),
        "sources": "AP \u00b7 CNN",
    },
    {
        "n": 8, "region": "EUROPE", "topic": "NATIONAL DAY", "scene": "finland",
        "headline": "Finland marks 109 years of independence",
        "brief": (
            "109 years after 1917: the presidential reception in Helsinki, "
            "candles in windows nationwide, the wartime generation honoured."
        ),
        "sources": "Yle \u00b7 Reuters",
    },
    {
        "n": 9, "region": "AMERICAS", "topic": "MILITARY", "scene": "forthood",
        "headline": "Fort Hood executes Hasan \u2014 the first since 1961",
        "brief": (
            "Died by firing squad Saturday, 1:17 p.m. local \u2014 Sunday in "
            "Asia \u2014 the first US military execution in 65 years. He "
            "murdered 13 in 2009."
        ),
        "sources": "AP \u00b7 CNN \u00b7 Reuters",
    },
    {
        "n": 10, "region": "AMERICAS", "topic": "MARKETS", "scene": "wallstreet",
        "headline": "Wall Street starts 23-hour trading tonight",
        "brief": (
            "Nasdaq, NYSE Arca, Cboe EDGX, MEMX and 24X start 23-hour "
            "trading at 9 p.m. Eastern tonight. The NYSE stays on "
            "regular hours."
        ),
        "sources": "Reuters \u00b7 WSJ",
    },
    {
        "n": 11, "region": "LAT AM", "topic": "DISASTER", "scene": "ecuador",
        "headline": "Ecuador floods kill 34, thousands displaced",
        "brief": (
            "Floods and landslides killed 34 and affected 16,000+, with "
            "rivers still rising in the coastal provinces. More rain is "
            "forecast."
        ),
        "sources": "Reuters \u00b7 AFP",
    },
    {
        "n": 12, "region": "OCEANIA", "topic": "WEATHER", "scene": "australia",
        "headline": "Forty degrees across Australia as fire danger turns extreme",
        "brief": (
            "Inland towns passed 40\u00b0C \u2014 Marree 47 \u2014 with extreme "
            "fire danger in Victoria and South Australia. Sydney cooled "
            "to 29."
        ),
        "sources": "BOM \u00b7 Reuters",
    },
    {
        "n": 13, "region": "SPORT", "topic": "FORMULA 1", "scene": "f1",
        "headline": "Hadjar takes a first pole as Abu Dhabi decides the title",
        "brief": (
            "Hadjar\u2019s first career pole at Yas Marina, ahead of the "
            "Norris\u2013Verstappen title decider. Lights out is at "
            "13:00 UTC today."
        ),
        "sources": "Reuters \u00b7 Formula 1",
    },
    {
        "n": 14, "region": "SPORT", "topic": "CHESS", "scene": "chess",
        "headline": "Sindarov leads Gukesh in the Candidates final",
        "brief": (
            "Sindarov leads world champion Gukesh 5\u00bd\u20133\u00bd in the "
            "Candidates final; one draw wins it. The winner earns a "
            "world-title match."
        ),
        "sources": "FIDE \u00b7 Chess.com",
    },
]

# ------------------------------------------------------------------ ALSO
# (region, text) — one line each, telegram style, numbered on the page.

ALSO = [
    ("AMERICAS", "Trump names UN ambassador Waltz press secretary; he starts 1 January"),
    ("MIDEAST", "Doha Forum: Iran\u2019s Araghchi warns a US-Israeli attack is likely"),
    ("EUROPE", "Ukraine: a third of the country is without power after Russian strikes"),
    ("MIDEAST", "Syria: a year since Assad fell \u2014 the anniversary falls on Monday"),
    ("ASIA", "Taiwan takes delivery of its first F-16V jets from the US"),
    ("LAT AM", "Venezuela: the US blocks $20bn in oil cash bound for Caracas"),
    ("ASIA", "China stages a live-fire air drill near Taiwan for a second day"),
    ("ASIA", "Indonesia: the flood death toll passes 1,000 as waters recede"),
    ("AMERICAS", "Canada: wildfire smoke drifts south over US cities again"),
    ("MARKETS", "Bitcoin at $43,168 in the small hours, down 3.7% early Sunday"),
    ("MIDEAST", "Yemen: Saudi-backed forces retake the port of Mukalla"),
    ("OCEANIA", "Tasmania: the Flinders Island fire has burned 17,000 hectares"),
    ("OCEANIA", "New South Wales: total fire bans across Greater Sydney"),
    ("ASIA", "Hong Kong: the tower-fire death toll reaches 159"),
    ("MIDEAST", "Iran claims it seized the US rescue drone boat; CENTCOM denies it"),
    ("MIDEAST", "Doha Forum closes with calls for a Gaza truce"),
]

# ------------------------------------------------------------- KPI strip
# (superscript, big figure, label) — in story order, 1-6.

KPIS = [
    ("1", "5 tankers", "ablaze east of Hormuz"),
    ("2", "1.15m voters", "Gambia\u2019s count \u2014 tonight"),
    ("3", "48 seats", "13 short of the 61 needed"),
    ("4", "3rd night", "of Houthi fire on Riyadh"),
    ("5", "1,000+", "evacuated at Reko Diq"),
    ("6", "600,000+", "Russian dead, says MI6"),
]

# --------------------------------------------------------------- timeline
# (UTC, text) — all Sunday, printed directly under the masthead.

TIMELINE = [
    ("00:00", "Strait shut"),
    ("07:00", "Banjul count"),
    ("12:00", "Doha, final day"),
    ("13:00", "Abu Dhabi GP"),
    ("17:00", "Gambia result"),
    ("22:00", "Eisenkot deadline"),
]

# ------------------------------------------------------------- date-check
# Only genuinely not-Sunday items, each day-tagged. This box is the
# paper's proof of date discipline — two of the field's heroes fail it.

DATE_CHECK = [
    "Japan\u2019s M5.7 quake, 22 hurt \u2014 8 Nov",
    "Niger Sanam attack, 13 dead \u2014 26 Nov",
    "US F-16 down off Oman \u2014 Fri 4 Dec",
    "Fujian tunnel fire, 26 dead \u2014 Fri 4 Dec",
    "US jobs data \u2014 released Fri 5 Dec",
    "Gambia voted Sat; the count is Sunday",
    "Fort Hood Sat 19:17 UTC = Sunday in Asia",
]

# ---------------------------------------------------------------- counts

def counts():
    carded = HEROES + CARDS
    regions = {}
    for s in carded:
        regions[s["region"]] = regions.get(s["region"], 0) + 1
    total = len(carded) + len(ALSO)
    return {
        "stories": total,
        "carded": len(carded),
        "heroes": len(HEROES),
        "cards": len(CARDS),
        "also": len(ALSO),
        "regions": regions,
        "n_regions": len(regions),
    }


if __name__ == "__main__":
    c = counts()
    print(c)
    assert c["stories"] == 30, c
    assert c["carded"] == 14, c
    assert c["n_regions"] == 9, c
    assert sum(c["regions"].values()) == 14, c
    print("stories.py OK: 30 stories, 14 carded, 9 regions, tallies sum")
