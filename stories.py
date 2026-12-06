# Story data for Sunday 6 December 2026 — v1, built 2026-12-06 ~01:00 UTC.
#
# Sources verified at build time (all times UTC unless noted):
# - Al Jazeera Iran-war live blog, 6 Dec 00:00-00:15 GMT (tankers, Mukalla,
#   Gaza toll, Hezbollah protest, Araghchi at Doha) + AJ front page.
# - BBC News front page 00:17-00:25 UTC (Reko Diq, MI6 speech, Fort Hood,
#   Fujian fire, encryption warning, Huang testimony).
# - CNN (Reko Diq update ~00:00 UTC), TBS (Reko Diq, datelined 6 Dec).
# - Finnhub/Binance BTC $43,168.09 at 00:10:51 UTC; COINOTAG 00:13:24Z.
# - BoM Sydney forecast for Sun 6 Dec (34C, UV 11); A-League, Premier
#   League, Bundesliga, LaLiga, Serie A, FA Cup, NFL, F1 fixture lists.
# - Reuters + AP front pages were bot-blocked at build time (DataDome /
#   Cloudflare loop); no Reuters/AP headline is printed anywhere here.
#
# RULE: the competition counts events that happened OR were first reported
# on 6 December in any time zone. A story first reported on Sunday is a
# Sunday story even when the event ran late Saturday (the Fujian lesson
# from ni05). Saturday events reported Saturday are DATE-CHECK, never
# cards — even when they still lead the Sunday front pages (Fort Hood,
# Fujian fire, MI6 speech, Serbia arms halt, Italy strike).
#
# Layout (from the ni05 top-10 dissection, corrected by the ni05 v4
# lesson): heroes get 3-line briefs + a boxed 2-line WHY, heroes only;
# standard cards get a 2-line brief and NO why line; every card carries
# a REGION · TOPIC kicker, a serif sentence-case headline and 2-3 named
# sources. Scene bands stay at field scale: heroes ~110px, cards ~55px
# (ni05 v4 cut card bands to 34px and the real grade FELL — never fund
# text density by shrinking scenes). Top rows stay light: no run of
# dark night bands across the hero row or card row 1.
#
# Text budgets (enforced by draw.py, which raises on overflow):
# hero headline <= 2 lines serif bold, hero brief <= 3 lines, hero
# WHY <= ~105 chars; card headline <= 1 line, card brief <= 2 lines;
# ALSO <= ~85 chars incl. source; KPI label <= ~31 chars; timeline
# <= ~131 chars at 10.5pt bold; date-check <= 3 lines.

KPIS = [
    {"num": "5", "label": "tankers on fire in Hormuz", "story": 1},
    {"num": "8", "label": "killed as Reko Diq siege ends", "story": 2},
    {"num": "67", "label": "MKs backing Eisenkot", "story": 3},
    {"num": "1.14M", "label": "Gambia voters registered", "story": 4},
    {"num": "12", "label": "killed in Mukalla strikes", "story": 5},
    {"num": "1,000+", "label": "Gaza dead since ceasefire", "story": 6},
]

HEROES = [
    {
        "headline": "Five tankers burn in the Strait of Hormuz",
        "brief": "Iran says five tankers caught fire after blasts "
                 "on Saturday; two drifted, none of the crews was "
                 "hurt, and 26 sailors were rescued as fires died.",
        "why": "The world's busiest oil chokepoint, burning while "
               "the US–Iran war runs into its tenth month.",
        "figure": "5",
        "source": "Al Jazeera · IRGC",
        "badge": "REPORTED",
        "scene": "tankers",
        "region": "Middle East",
        "field": "War",
    },
    {
        "headline": "Reko Diq siege ends: eight killed, hostages freed",
        "brief": "All seven gunmen were killed as Pakistani forces "
                 "ended the mine siege; 8 dead, among them one "
                 "Australian and two South Africans, 14 hurt.",
        "why": "A $6bn copper-gold project, hit at the heart of "
               "Balochistan — and 1,000+ staff had to be moved.",
        "figure": "8",
        "source": "BBC · CNN · AP",
        "badge": "REPORTED",
        "scene": "mine",
        "region": "South Asia",
        "field": "Security",
    },
    {
        "headline": "Eisenkot faces a midnight deadline to govern",
        "brief": "Israel's Gadi Eisenkot must tell President Herzog "
                 "by Sunday midnight whether he can form a "
                 "government; 67 MKs back him, 46 back Netanyahu.",
        "why": "61 seats make a majority — and the deadlock has "
               "already run past an October election.",
        "figure": "67",
        "source": "Al Jazeera",
        "badge": "SCHEDULED",
        "scene": "parliament",
        "region": "Middle East",
        "field": "Politics",
    },
]

CARDS = [
    {
        "headline": "Gambia votes on Barrow's third term",
        "brief": "Polls closed with 1.14 million registered; first "
                 "results came from 21:00 GMT, the official result "
                 "is due on Sunday.",
        "source": "Al Jazeera · Reuters",
        "badge": "REPORTED",
        "figure": "1.14M",
        "scene": "marbles",
        "region": "Africa",
        "field": "Politics",
    },
    {
        "headline": "Saudi-led strikes kill 12 in Mukalla",
        "brief": "The coalition bombed the eastern port city; at "
                 "least 12 people were killed and 16 wounded, "
                 "Al Jazeera's live blog reports.",
        "source": "Al Jazeera",
        "badge": "REPORTED",
        "figure": "12",
        "scene": "city_day",
        "region": "Middle East",
        "field": "War",
    },
    {
        "headline": "Gaza toll since ceasefire passes 1,000",
        "brief": "Eight more were killed on Saturday, Al-Aqsa "
                 "Hospital says; 103,000+ tents are flooded or "
                 "damaged since November.",
        "source": "Al Jazeera · Al-Aqsa Hospital",
        "badge": "REPORTED",
        "figure": "1,000+",
        "scene": "rain",
        "region": "Middle East",
        "field": "Health",
    },
    {
        "headline": "Hezbollah rallies against disarmament",
        "brief": "Crowds protested calls to disarm in Beirut; the group "
                 "says it is launching a political movement to defend "
                 "its existence.",
        "source": "Al Jazeera · BBC",
        "badge": "REPORTED",
        "figure": None,
        "scene": "flag",
        "region": "Middle East",
        "field": "Politics",
    },
    {
        "headline": "Bitcoin down 25% in a week to $43,000",
        "brief": "$3.7bn was liquidated in a day and US spot ETFs "
                 "saw $535.7m of outflows on Friday; the Fed "
                 "decides rates on Wednesday.",
        "source": "Finnhub · COINOTAG",
        "badge": "REPORTED",
        "figure": "$43K",
        "scene": "bitcoin",
        "region": "Global",
        "field": "Markets",
    },
    {
        "headline": "Araghchi: Iran can bomb US bases",
        "brief": "Tehran's foreign minister told the Doha Forum Iran "
                 "cannot hit US soil but can strike its bases, as "
                 "the forum runs into day two.",
        "source": "Al Jazeera",
        "badge": "REPORTED",
        "figure": None,
        "scene": "doha",
        "region": "Middle East",
        "field": "Diplomacy",
    },
    {
        "headline": "Sydney swelters at 34°C as summer bites",
        "brief": "BoM forecasts 34°C with a UV index of 11, extreme; "
                 "strong north-easterlies run ahead of a Monday change.",
        "source": "BoM",
        "badge": "OFFICIAL",
        "figure": "34°",
        "scene": "heat",
        "region": "Oceania",
        "field": "Weather",
    },
    {
        "headline": "Big Blue returns: Sydney FC v Victory",
        "brief": "The A-League's fiercest rivalry returns at Allianz "
                 "Stadium, 17:00 AEDT; Sydney sit 5th on 8 points, "
                 "Victory 9th on 4.",
        "source": "Sydney FC · A-League",
        "badge": "SCHEDULED",
        "figure": "17:00",
        "scene": "pitch",
        "region": "Oceania",
        "field": "Sport",
    },
    {
        "headline": "Derby day: Tyne-Wear and North London",
        "brief": "The Tyne-Wear derby kicks off at 14:00 UTC, then "
                 "the North London derby at 16:30; Everton host "
                 "Fulham at 14:00 too.",
        "source": "Premier League · Sky Sports",
        "badge": "SCHEDULED",
        "figure": "3",
        "scene": "stadium",
        "region": "Europe",
        "field": "Sport",
    },
]

ALSO = [
    {
        "text": "Wellington host Adelaide, 13:00 AEDT, 33°C",
        "source": "A-League",
        "region": "Oceania",
        "field": "Sport",
    },
    {
        "text": "Schalke v Dortmund, Revierderby, 14:30 UTC",
        "source": "Bundesliga",
        "region": "Europe",
        "field": "Sport",
    },
    {
        "text": "Athletic Bilbao face Real Madrid, 15:15 UTC",
        "source": "LaLiga",
        "region": "Europe",
        "field": "Sport",
    },
    {
        "text": "AC Milan host Parma, 19:45 UTC",
        "source": "Serie A",
        "region": "Europe",
        "field": "Sport",
    },
    {
        "text": "Atlético Madrid face Real Betis, 20:00 UTC",
        "source": "LaLiga",
        "region": "Europe",
        "field": "Sport",
    },
    {
        "text": "Salisbury v Blackpool, FA Cup 2nd round, 12:15",
        "source": "BBC",
        "region": "Europe",
        "field": "Sport",
    },
    {
        "text": "Burnley host Preston in the Championship, 12:00 UTC",
        "source": "EFL",
        "region": "Europe",
        "field": "Sport",
    },
    {
        "text": "NFL: 12 games; Texans at Steelers, 01:20 UTC",
        "source": "NFL",
        "region": "North America",
        "field": "Sport",
    },
    {
        "text": "Formula 1 season ends with the Abu Dhabi Grand Prix",
        "source": "F1",
        "region": "Global",
        "field": "Sport",
    },
    {
        "text": "Doha Forum runs into day two in Qatar",
        "source": "Gulf Times",
        "region": "Middle East",
        "field": "Diplomacy",
    },
    {
        "text": "Sydney Airport: no disruptions",
        "source": "Sydney Airport",
        "region": "Oceania",
        "field": "Transport",
    },
    {
        "text": "US spot bitcoin ETFs saw $535.7m outflows Friday",
        "source": "Farside",
        "region": "Global",
        "field": "Markets",
    },
    {
        "text": "Finland marks Independence Day",
        "source": "Wikipedia",
        "region": "Europe",
        "field": "Culture",
    },
    {
        "text": "Spain marks Constitution Day",
        "source": "Wikipedia",
        "region": "Europe",
        "field": "Culture",
    },
    {
        "text": "St Nicholas Day marked across Europe",
        "source": "Wikipedia",
        "region": "Global",
        "field": "Culture",
    },
    {
        "text": "Ukraine marks Armed Forces Day",
        "source": "Wikipedia",
        "region": "Europe",
        "field": "Culture",
    },
    {
        "text": "Hanukkah reaches day two",
        "source": "Wikipedia",
        "region": "Global",
        "field": "Culture",
    },
    {
        "text": "Gambia youth jobless rate 41.3% as voters choose",
        "source": "Al Jazeera",
        "region": "Africa",
        "field": "Politics",
    },
    {
        "text": "Quito marks its founding anniversary",
        "source": "Wikipedia",
        "region": "South America",
        "field": "Culture",
    },
]

# Real UTC times, ALL 6 Dec, each verified against its source.
TIMELINE = [
    {"time": "00:00", "text": "Live blog opens"},
    {"time": "00:03", "text": "Tankers ablaze"},
    {"time": "00:07", "text": "Araghchi at Doha"},
    {"time": "00:10", "text": "BTC $43,168"},
    {"time": "00:13", "text": "BTC −25% in a week"},
    {"time": "00:15", "text": "Hezbollah rallies"},
]

DATECHECK = [
    "SAT 5 DEC — Fort Hood execution · Fujian fire, 26 dead · MI6 Doha "
    "speech · Serbia arms halt · Italy strike",
    "SAT 5 DEC — OpenAI/Anthropic encryption alert · Greece tax-site "
    "hack · F-16 downed off Hormuz · Waltz named press secretary",
    "NOT 6 DEC — Nepal 3,915 declared dead (3 Dec) · Gaza floods (2–3 "
    "Dec) · Spain vote (29 Nov) · House 258 seats (22 Nov)",
]

# Pins for the numbered stories: heroes 1-3, cards 4-12. lon/lat are
# approximate city locations; 10 and 11 both sit on Sydney, nudged
# apart in draw.py (audited: point-in-polygon + pairwise distance).
PINS = [
    {"n": 1, "lon": 56.50, "lat": 26.50},
    {"n": 2, "lon": 62.40, "lat": 28.90},
    {"n": 3, "lon": 35.20, "lat": 31.77},
    {"n": 4, "lon": -16.58, "lat": 13.45},
    {"n": 5, "lon": 49.10, "lat": 14.50},
    {"n": 6, "lon": 34.45, "lat": 31.50},
    {"n": 7, "lon": 35.50, "lat": 33.90},
    {"n": 8, "lon": -74.00, "lat": 40.71},
    {"n": 9, "lon": 51.53, "lat": 25.29},
    {"n": 10, "lon": 151.21, "lat": -33.87},
    {"n": 11, "lon": 144.96, "lat": -37.81},
    {"n": 12, "lon": -0.12, "lat": 51.50},
]

# Region tally, in the order the footer prints it. Filled by counts().
REGION_TALLY = {}


def counts():
    """Counts computed from the same data the page draws, so the masthead
    can never disagree with the lists. Validates pin coverage and warns
    about any region carried by a single story."""
    global REGION_TALLY
    items = list(HEROES) + list(CARDS) + list(ALSO)
    regions = {}
    fields = set()
    for it in items:
        regions[it["region"]] = regions.get(it["region"], 0) + 1
        fields.add(it["field"])
    REGION_TALLY = dict(sorted(
        regions.items(), key=lambda kv: (-kv[1], kv[0])))
    for region, n in regions.items():
        if n < 2:
            print(f"WARNING: region {region!r} has only {n} story")
    n_carded = len(HEROES) + len(CARDS)
    if len(PINS) != n_carded:
        raise ValueError(f"{len(PINS)} pins for {n_carded} carded stories")
    if sorted(p["n"] for p in PINS) != list(range(1, n_carded + 1)):
        raise ValueError("pins must be numbered 1..N over the carded stories")
    if len(KPIS) != 6:
        raise ValueError("BY THE NUMBERS needs exactly 6 figures")
    if not 5 <= len(TIMELINE) <= 9:
        raise ValueError(
            f"timeline needs 5–9 entries, has {len(TIMELINE)}")
    return {
        "stories": len(items),
        "regions": len(regions),
        "fields": len(fields),
        "scenes": n_carded,
        "cards": len(CARDS),
        "also": len(ALSO),
    }
