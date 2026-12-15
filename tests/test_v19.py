"""v19 : LinkedIn via Firecrawl (HarvestAPI), catégorie Stratégie & Ops, The Muse désactivé."""
import json, os, sys, tempfile, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import filters, sources, tracker
from store import Store

tracker.LOG_PATH = os.path.join(tempfile.mkdtemp(), "l")
sources.time.sleep = lambda s: None
tracker.workday_maintenance = lambda now=None: False

# 1. Analyse d'une réponse HarvestAPI
el = {"elements": [
    {"id": "111", "title": "Off-Cycle Intern, Financial and Valuation Advisory - London", "company": {"name": "Houlihan Lokey"},
     "location": {"linkedinText": "London"}, "postedAgo": "23 hours ago"},
    {"id": "222", "title": "Strategy & Operations Intern", "company": {"name": "Revolut"}, "location": {"linkedinText": "London (Hybrid)"},
     "postedAgo": "3 days ago"},
    {"id": "333", "title": "Software Engineering Intern", "company": {"name": "Revolut"}, "location": {"linkedinText": "London"},
     "postedAgo": "1 week ago"}]}
jobs = sources.parse_harvest(el)
assert [j["ext_id"] for j in jobs] == ["111", "222", "333"] and all(j["source"] == "LinkedIn" and j["harvest"] for j in jobs)
assert jobs[0]["url"] == "https://www.linkedin.com/jobs/view/111/" and jobs[0]["posted"]

# 2. Appel Firecrawl : rotation, budget de pages, clé absente
calls = []
def fake_http(url, method="GET", data=None, headers=None, timeout=25):
    calls.append((url, data, headers))
    assert url == "https://api.firecrawl.dev/v2/scrape" and headers["Authorization"] == "Bearer fc-test"
    assert all(c["options"]["employmentType"] == "internship" for c in data["alexandria"])
    return 200, json.dumps({"success": True, "data": {"alexandria": [{"data": el} for _ in data["alexandria"]]}})
sources.http = fake_http
cfg = tracker._merge(tracker.DEFAULT_CONFIG, {})
os.environ.pop("FIRECRAWL_API_KEY", None)
try:
    sources.collect_harvest(cfg, lambda *a: None, {})
    raise AssertionError("clé absente : erreur attendue")
except sources.SourceError:
    pass
os.environ["FIRECRAWL_API_KEY"] = "fc-test"
st = {"offset": 0, "pages": 4}
out = sources.collect_harvest(cfg, lambda *a: None, st)
assert len(calls[-1][1]["alexandria"]) == 4 and st["offset"] == 4 and len(out) == 3
n = len(sources.harvest_tasks(cfg))
assert n == 2 * len(sources.HARVEST_THEMES["fr"]) + 5 * len(sources.HARVEST_THEMES["en"])  # v22 : France et Londres x2
st2 = {"offset": n - 1, "pages": 2}
sources.collect_harvest(cfg, lambda *a: None, st2)
assert st2["offset"] == 1  # la rotation reboucle

# 3. Passage complet : les offres Firecrawl sont retenues sans page de détail LinkedIn
cfg2 = tracker._merge(tracker.DEFAULT_CONFIG, {"linkedin": {"enabled": False}, "wttj": {"enabled": False},
                                               "workday": {"enabled": False}, "mcf": {"enabled": False}, "muse": {"enabled": False},
                                               "reed": {"enabled": False}})
cfg2["sites"] = []
store = Store(":memory:")
store.set_meta("seeded:LinkedIn (Firecrawl)", "1")
t = tracker.Tracker(cfg2, store)
sources.linkedin_detail = lambda *a: (_ for _ in ()).throw(AssertionError("pas de page de détail"))
new, _ = t.cycle()
titles = sorted(o["title"] for o in store.offers())
assert titles == ["Off-Cycle Intern, Financial and Valuation Advisory - London", "Strategy & Operations Intern"], titles
assert all(len(c[1]["alexandria"]) <= 1 for c in calls[-1:])  # 1 page par passage horaire
assert store.get_meta("last_run:LinkedIn (Firecrawl)") and int(store.get_meta("hv_offset")) == 1  # 24 pages/jour, toutes les heures
# 2e passage dans l'heure : pas d'appel (budget)
before = len(calls)
t.cycle()
assert len(calls) == before

# 4. Catégorie Stratégie & Ops
ok = [("Strategy & Operations Intern", "Revolut"), ("BizOps Intern", "Stripe"), ("Chief of Staff Intern (H/F)", "IRO"),
      ("Founders Associate (Internship)", "Raison"), ("Stage - Corporate Strategy (f/h/n)", "OVHcloud"),
      ("Stage Bras-Droit CEO", "Tamtam"), ("Product & AI Operations Intern", "Alma")]
ko = [("Stage Marketing Strategy", "L'Oréal"), ("Consultant Stratégie IA - Stage", "Onepoint"), ("Operations Intern", "BNP Paribas"),
      ("Supply Chain Operations Intern", "Amazon"), ("Stage Merchandising & Stratégie", "GIVENCHY"), ("Software Engineer Intern", "Stripe")]
for ti, co in ok:
    r = filters.classify(ti, "Paris", "", "", company=co)
    assert r["ok"] and r["category"] == "Stratégie & Ops", (ti, r)
for ti, co in ko:
    assert not filters.classify(ti, "Paris", "", "", company=co)["ok"], ti
assert filters.classify("Stage M&A", "Paris", "", "", company="Danone")["category"] == "M&A / IBD"
assert filters.classify("Trading Operations Intern", "Geneva", "", "", company="Trafigura")["category"] == "Commodities"
assert not tracker.DEFAULT_CONFIG["muse"]["enabled"]
print("v19 : OK")
assert filters.region_of("London (On-site)") == "Londres" and filters.region_of("Greater London (On-site)") == "Londres"
assert filters.region_of("London, Ontario, Canada") is None
print("lieux LinkedIn avec mode de travail : OK")
