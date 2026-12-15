"""v22 : intitulés finance français de l'audit LinkedIn Paris du 15/12, stage/alternance, rotation Firecrawl."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import filters as f, sources, tracker

YES = [("Analyste M et A H/F - Paris", "Baker Tilly France"),
       ("Internship - Special Opportunities (H/F)", "Tikehau Capital"),
       ("ANALYSTE FINANCIER STAGIAIRE - EVALUATION FINANCIERE (H/F)", "FINEXSI"),
       ("Stage/Alternance Analyste de Financement et M&A F/H", "Mexens"),
       ("Stage - Assistant Vendeur H/F", "La Banque Postale"),
       ("Stage - Real Estate Structured Finance (f/m/d)", "HSBC"),
       ("Stage - Gestion de Fonds Immobiliers H/F", "Swiss Life Asset Managers France"),
       ("Stagiaire - Analyste Fonds cotés - H/F", "Milleis Banque"),
       ("Stage - Analyste Crédit Grandes Entreprises - F/H", "La Banque Postale"),
       ("Stage - 6 mois - Structured Export Solutions F/H", "Natixis Corporate & Investment Banking"),
       ("Stage - 6 mois - Assistant Chargé d'Affaires - Critical Metals & Mobility F/H", "Natixis Corporate & Investment Banking"),
       ("Equity Listing Analyst Intern", "Euronext")]
NO = [("Stage - Analyste Acquisitions et Investissements H/F/X", "CHANEL"),
      ("STAGE - Chargé d'Affaires Entreprises Adjoint H/F", "Crédit Agricole d'Ile-de-France"),
      ("Stage Vendeur boutique", "Sephora"), ("Asset Manager Immobilier - Stage", "Nexity"),
      ("Stage Comptable fonds immobiliers", "Swiss Life Asset Managers France"),
      ("Alternance Analyste M&A", "Rothschild"), ("Stage - Gestionnaire Middle Office Financements Structurés H/F", "La Banque Postale")]
for t, c in YES:
    r = f.classify(t, "Paris", "", "Internship", company=c)
    assert r["ok"], (t, c, r)
for t, c in NO:
    r = f.classify(t, "Paris", "", "Internship", company=c)
    assert not r["ok"], (t, c, r)

cfg = tracker.DEFAULT_CONFIG
tasks = sources.harvest_tasks(cfg)
zones = [x["zone"] for x in tasks]
assert zones.count("France") == 2 * len(sources.HARVEST_THEMES["fr"]) and zones.count("Dublin") == len(sources.HARVEST_THEMES["en"])
h = cfg["harvest"]
per_day = 1440 / h["every_minutes"] * round(h["pages_per_day"] * h["every_minutes"] / 1440)
assert per_day * 31 <= 1000, per_day  # forfait Firecrawl gratuit : 1 000 crédits par mois
print("v22 OK")
r = f.classify("Sales Development Representative - French Mid-Market (Internship / Alternance)", "Paris", "", "Internship", company="Napta")
assert not r["ok"], r
assert f.classify("Fixed Income Sales Intern", "Paris", "", "Internship", company="MUFG")["category"] == "Sales & Trading"
print("v22 SaaS OK")
