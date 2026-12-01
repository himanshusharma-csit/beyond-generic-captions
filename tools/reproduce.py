#!/usr/bin/env python3
"""Recompute every number of the manuscript and supplement that the released data support, and compare it with
the value printed in the article. Writes results/reproduced_numbers.csv (id, location, quantity, manuscript,
recomputed, status) and prints a summary. Exit code 0 = every check matches.
Usage: python3 -I tools/reproduce.py
"""
import csv, json, math, re, sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
D = lambda n: list(csv.DictReader(open(ROOT / "data" / n, encoding="utf-8")))
checks = []


def check(cid, where, what, printed, value):
    ok = str(printed) == str(value)
    checks.append({"id": cid, "location": where, "quantity": what, "manuscript": printed,
                   "recomputed": value, "status": "match" if ok else "MISMATCH"})


pct = lambda a, b: f"{100 * a / b:.1f}"

# ---- Search and de-duplication (Sec. II-B, Fig. 1, Table S1) --------------------------------------------
dd = json.load(open(ROOT / "data" / "dedup_counts.json"))
ids = D("records_ids.csv"); src = Counter(r["source"] for r in ids)
check("S1", "Sec. II-B; Table S1", "S1 records", 5998, dd["S1"])
check("S2", "Sec. II-B; Table S1", "S2 records", 3087, dd["S2"])
check("A1", "Sec. II-B; Table S1", "A1 records", 951, dd["A1"])
check("ident", "Fig. 1", "records identified", 10036, dd["S1"] + dd["S2"] + dd["A1"])
check("dup", "Sec. II-B; Fig. 1", "duplicates removed", 2180, dd["S1"] + dd["S2"] + dd["A1"] - len(ids))
check("dupArxiv", "Sec. II-B; Fig. 1", "arXiv copies of Scopus records", 410, dd["A1"] - src["A1"])
check("dupScopus", "Sec. II-B; Fig. 1", "same DOI + same title/year", 1603 + 167, dd["S1"] + dd["S2"] - src["S1"] - src["S2"])
check("screened", "Sec. II-D; Fig. 1", "records screened", 7856, len({r["rec_id"] for r in ids}))

# ---- Phase 1 dual screening (Sec. II-D) ------------------------------------------------------------------
dual = [{"source": r["source"], "A_decision": r["phase1_A_decision"], "B_decision": r["phase1_B_decision"]}
        for r in ids if r["phase1_A_decision"]]
check("p1n", "Sec. II-D; Fig. 1", "phase-1 sample size", 1571, len(dual))
dsrc = Counter(r["source"] for r in dual)
check("p1share", "Sec. II-D", "phase-1 sample share of each source (%)", "20.0/20.0/20.0",
      "/".join(pct(dsrc[s], src[s]) for s in ("S1", "S2", "A1")))


def kappa(pairs):
    n = len(pairs); cats = sorted({c for p in pairs for c in p})
    po = sum(a == b for a, b in pairs) / n
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    pa = {c: ca[c] / n for c in cats}; pb = {c: cb[c] / n for c in cats}
    pe = sum(pa[c] * pb[c] for c in cats); k = (po - pe) / (1 - pe)
    pij = Counter(pairs)
    s1 = sum((pij[(c, c)] / n) * (1 - (pa[c] + pb[c]) * (1 - k)) ** 2 for c in cats)
    s2 = (1 - k) ** 2 * sum((pij[(i, j)] / n) * (pb[i] + pa[j]) ** 2 for i in cats for j in cats if i != j)
    se = math.sqrt(max(s1 + s2 - (k - pe * (1 - k)) ** 2, 0) / n) / (1 - pe)
    return k, k - 1.96 * se, k + 1.96 * se, po


b = lambda v: "Exclude" if v == "Exclude" else "Proceed"
k2, lo, hi, po = kappa([(b(r["A_decision"]), b(r["B_decision"])) for r in dual])
k3 = kappa([(r["A_decision"], r["B_decision"]) for r in dual])[0]
check("kappa", "Sec. II-D", "Cohen's kappa, exclude vs proceed", "0.63", f"{k2:.2f}")
check("kappaCI", "Sec. II-D", "95% CI", "0.59-0.68", f"{lo:.2f}-{hi:.2f}")
check("agree", "Sec. II-D", "observed agreement (%)", "86.7", f"{100 * po:.1f}")
check("kappa3", "Sec. II-D", "Cohen's kappa, three-way", "0.61", f"{k3:.2f}")

# ---- Phase 2 outcome and systematic map (Sec. II-D, Fig. 1, Sec. VIII, Table 8) -------------------------
t1 = D("tier1_coding.csv")
inc = [r for r in t1 if r["decision"] == "Include"]
check("exE17", "Sec. II-D; Fig. 1", "excluded E1-E7", 1634, len(ids) - len(t1))
check("exR", "Sec. II-D; Fig. 1", "excluded R (related task)", 990, sum(r["reason"] == "R" and r["decision"] != "Include" for r in t1))
check("exE9", "Sec. II-D; Fig. 1", "excluded E9", 2573, sum(r["reason"] == "E9" and r["decision"] != "Include" for r in t1))
check("map", "Abstract; Sec. II-D; Fig. 1", "systematic map (included records)", 2659, len(inc))
top = Counter(r["top"] for r in inc)
SUB = [("MIC", "Healthcare & Medical", 282), ("RS", "Remote Sensing", 222), ("A&S", "Assistive & Safety", 107),
       ("Media", "Media & Content Creation", 67), ("I&E-Com", "Industrial & E-Commerce", 54),
       ("CHIC", "Cultural Heritage", 32), ("UW", "Underwater", 14)]
daic = sum(top[c] for c, _, _ in SUB)
check("daic", "Sec. VIII; Table 8", "DAIC records", 778, daic)
check("daicPct", "Sec. VIII", "DAIC share of the map (%)", "29.3", pct(daic, len(inc)) if inc else "")
check("gic", "Sec. VIII", "GIC records", 1871, top["GIC"])
check("unclear", "Sec. VIII", "records not assignable", 10, top["Unclear"])
fw = [r for r in D("frameworks.csv") if r["is_captioning"] == "yes" and r["year"].isdigit() and int(r["year"]) >= 2021]
T2 = {"MIC": "MIC", "RS": "RS", "A&S": ("Assistive", "Safety"), "Media": ("Media-News", "Media-Social"),
      "I&E-Com": "ECom", "CHIC": "CHIC", "UW": "UW"}
n2 = {c: sum(r["category"] in ((T2[c],) if isinstance(T2[c], str) else T2[c]) for r in fw) for c in T2}
N2 = sum(n2.values())
TABLE8_T2 = {"MIC": 19, "RS": 30, "A&S": 9, "Media": 10, "I&E-Com": 14, "CHIC": 10, "UW": 10}
TABLE8_RATIO = {"MIC": "0.5", "RS": "1.0", "A&S": "0.6", "Media": "1.1", "I&E-Com": "2.0", "CHIC": "2.4", "UW": "5.4"}
for c, name, printed in SUB:
    check(f"map_{c}", "Sec. VIII; Table 8", f"{name}: map records", printed, top[c])
    check(f"mapPct_{c}", "Sec. VIII; Table 8", f"{name}: share of DAIC (%)",
          pct(printed, 778), pct(top[c], daic) if daic else "")
    check(f"t2_{c}", "Table 8", f"{name}: frameworks reviewed in depth", TABLE8_T2[c], n2[c])
    r = (n2[c] / N2) / (top[c] / daic) if top[c] else float("nan")
    check(f"ratio_{c}", "Sec. VIII; Table 8", f"{name}: ratio of shares", TABLE8_RATIO[c], f"{r:.1f}")
check("micVsRs", "Sec. VIII", "MIC records / RS records", "1.3", f"{top['MIC'] / top['RS']:.1f}" if top["RS"] else "")
# sensitivity to grouping (Sec. VIII): Healthcare & Medical largest under every grouping
sub = Counter(r["subdomain"] for r in inc); rsicc = sum(r["top"] == "RS" and r["task"] == "RSICC" for r in inc)
groupings = {
    "RS+UW merged": {"MIC": top["MIC"], "RS+UW": top["RS"] + top["UW"]},
    "RSIC vs RSICC": {"MIC": top["MIC"], "RSIC": top["RS"] - rsicc, "RSICC": rsicc},
    "e-commerce vs inspection": {"MIC": top["MIC"], "ECom": sub["ECom"], "Inspection": sub["Inspection"], "RS": top["RS"]},
    "assistance vs safety": {"MIC": top["MIC"], "Assistive": sub["Assistive"], "Safety": sub["Safety"], "RS": top["RS"]},
}
for g, cnt in groupings.items():
    check(f"sens_{g}", "Sec. VIII", f"largest group, {g}", "MIC", max(cnt, key=cnt.get))

# ---- Frameworks reviewed in depth (Sec. II-E, V; Tables 2-6) ---------------------------------------------
cat = Counter(r["category"] for r in fw); vt = Counter(r["venue_type"] for r in fw)
check("fw", "Abstract; Sec. II-E", "frameworks reviewed in depth", 189, len(fw))
check("fwYears", "Sec. II-E", "publication years", "2021-2026", f"{min(int(r['year']) for r in fw)}-{max(int(r['year']) for r in fw)}")
check("venues", "Sec. II-E", "journal / conference / preprint", "141/44/4", f"{vt['journal']}/{vt['conference']}/{vt['preprint']}")
prov = Counter(r["provenance"].split(" (")[0] for r in D("tier2_provenance.csv"))
check("retrieved", "Sec. II-E; Fig. 1", "retrieved by the searches / added by the authors", "177/12", f"{prov['retrieved']}/{prov['added by the authors']}")
keys = {r["key"] for r in fw}
pr = [r for r in D("peer_review_benchmark.csv") if r["key"] in keys]
check("q12", "Sec. II-E; Fig. 1", "peer-reviewed and public benchmark", 148, sum(r["Q1_peer_reviewed"] == "1" and r["Q2_standard_benchmark"] == "1" for r in pr))
gs = Counter(r["decision"] for r in D("gic_selection.csv"))
check("gic63", "Sec. II-E", "GIC frameworks", 63, cat["GIC"])
check("gic31", "Sec. II-E; Table S3", "GIC frameworks that qualify", 31, gs["landmark"] + gs["citations"])
check("gic32", "Sec. II-E; Table S3", "other GIC frameworks", 32, gs["other_works"])
check("gicPrimary", "Table 6", "GIC-primary frameworks (GIC + linguistic + stylistic)", 87, cat["GIC"] + cat["Ling"] + cat["Style"])
check("daicFw", "Sec. V; Table 8", "DAIC frameworks", 102, N2)
mic = [r for r in fw if r["category"] == "MIC"]
check("micClin", "Sec. V-B1", "MIC frameworks with a clinical-efficacy measure", 10, sum((r["clinical_metric"] or "none") != "none" for r in mic))
rs = Counter(r["task"] for r in fw if r["category"] == "RS")
check("rsTasks", "Sec. V-B2", "RSIC / RSICC / RSIS", "19/10/1", f"{rs['RSIC']}/{rs['RSICC']}/{rs['RSIS']}")
check("uw", "Sec. V-B3", "underwater frameworks", 10, cat["UW"])
check("media", "Sec. V-B4", "news / social media frameworks", "8/2", f"{cat['Media-News']}/{cat['Media-Social']}")
check("insp", "Sec. V-B6", "industrial inspection frameworks", 6, sum(r["task"] == "Industrial Inspection IC" for r in fw))
lang = Counter(("Multilingual" if r["language"].startswith("Multilingual") else r["language"]) for r in fw if r["category"] == "Ling")
check("ling", "Sec. V-C1", "linguistic: Hindi/multi/Arabic/Assamese/Chinese/spoken", "5/4/1/1/1/1",
      "/".join(str(lang[k]) for k in ("Hindi", "Multilingual", "Arabic", "Assamese", "Chinese", "Untranscribed languages, spoken output")))
check("lingN", "Sec. V-C1", "linguistic (GIC-primary) frameworks", 13, cat["Ling"])
ac = Counter(r["rule"] for r in D("assignment_cases.csv"))
check("s5", "Table S5", "rows / R1 / R2 / R4", "27/9/3/12", f"{sum(ac.values())}/{ac['R1']}/{ac['R2']}/{ac['R4']}")

# Table 5 (MLLM)
m = D("mllm_adaptation.csv"); ad = [r["adaptation"] for r in m]
full = sum(a.startswith("Full") for a in ad); lora = ad.count("LoRA"); prompt = sum(a.startswith("Prompt (") for a in ad)
plearn = sum(a.startswith("Prompt learning") for a in ad)
check("mllm", "Sec. V-D; Table 5", "MLLM/LLM-based frameworks", 16, len(m))
check("mllmAd", "Sec. V-D", "full / LoRA / prompt / prompt learning / other", "5/4/3/1/3",
      f"{full}/{lora}/{prompt}/{plearn}/{len(m) - full - lora - prompt - plearn}")
check("mllmOwn", "Sec. V-D", "own benchmark only", 6, sum(r["benchmark_shared"] == "N" for r in m))
check("mllmCmp", "Sec. V-D", "compared with dedicated / on a public benchmark", "11/8",
      f"{sum(r['compared_dedicated'] == 'Y' for r in m)}/{sum(r['compared_dedicated'] == 'Y' and r['benchmark_shared'] == 'Y' for r in m)}")

# Table 6 (recomputed with the released regular expressions)
COLS = {"GIC": ("GIC", "Ling", "Style"), "MIC": ("MIC",), "RS": ("RS",), "UW": ("UW",), "Media": ("Media-News", "Media-Social"),
        "CHIC": ("CHIC",), "IEC": ("ECom",), "AS": ("Assistive", "Safety")}
mk = {r["key"] for r in m}
TABLE6 = {  # component: regex on the extraction fields (data/technique_matrix.csv), printed values of Table 6
    "CLIP or vision-language pretrained encoder": [10, 0, 1, 0, 1, 3, 4, 2],
    "CNN encoder (ResNet, VGG, DenseNet, Inception)": [37, 9, 24, 4, 8, 4, 5, 4],
    "LSTM or GRU decoder": [29, 4, 13, 3, 4, 2, 8, 5],
    "Transformer decoder": [46, 13, 15, 8, 6, 4, 4, 2],
    "Pretrained language model or LLM decoder": [9, 3, 1, 0, 1, 2, 2, 1],
    "MLLM or LLM-based captioning": [3, 4, 1, 0, 0, 2, 1, 1],
}
rules = {t["technique"]: t for t in D("technique_matrix.csv")}
for tech, printed in TABLE6.items():
    t = rules[tech]
    for (col, cats), pv in zip(COLS.items(), printed):
        sel = [r for r in fw if r["category"] in cats]
        if t["fields"] == "key":
            n = sum(r["key"] in mk for r in sel)
        else:
            rx = re.compile(t["regex"], re.I)
            n = sum(any(rx.search(r[f] or "") for f in t["fields"].split("+")) for r in sel)
        check(f"t6_{tech[:12]}_{col}", "Table 6", f"{tech} / {col}", pv, n)
for (col, cats), pv in zip(COLS.items(), [87, 19, 30, 10, 10, 10, 14, 9]):
    check(f"t6_total_{col}", "Table 6", f"frameworks / {col}", pv, sum(r["category"] in cats for r in fw))
t6 = lambda tech: sum(TABLE6[tech][1:])
check("t6text", "Sec. V-D", "DAIC: LSTM/GRU, transformer, CLIP, PLM, MLLM; GIC CLIP", "39/52/11/10/9/10",
      f"{t6('LSTM or GRU decoder')}/{t6('Transformer decoder')}/{t6('CLIP or vision-language pretrained encoder')}/"
      f"{t6('Pretrained language model or LLM decoder')}/{t6('MLLM or LLM-based captioning')}/{TABLE6['CLIP or vision-language pretrained encoder'][0]}")

# ---- Datasets (Sec. VI, Table S18) -------------------------------------------------------------------------
ds = D("datasets.csv"); g = [r for r in ds if r["category"].startswith("GIC")]; dd_ = [r for r in ds if not r["category"].startswith("GIC")]
check("ds", "Sec. VI; Table S18", "datasets", 61, len(ds))
check("dsSplit", "Sec. VI-C", "GIC / DAIC datasets", "22/39", f"{len(g)}/{len(dd_)}")
check("dsNonEnGIC", "Sec. VI-A, VI-C", "non-English GIC datasets", 9, sum(r["language"] != "English" for r in g))
check("dsNonEnDAIC", "Sec. VI-C; Sec. X", "English-only / non-English DAIC datasets", "33/6",
      f"{sum(r['language'] == 'English' for r in dd_)}/{sum(r['language'] != 'English' for r in dd_)}")
one = lambda v: bool(re.fullmatch(r"(\\textasciitilde\{\})?1", v.strip()))
check("dsOneRef", "Sec. VI-C", "single caption per image, DAIC / GIC", "23/5",
      f"{sum(one(r['refs_per_image']) for r in dd_)}/{sum(one(r['refs_per_image']) for r in g)}")
npub = [r for r in ds if r["public"] in ("no", "request")]
check("dsNotPublic", "Sec. VI-C", "not public / of which DAIC", "9/7", f"{len(npub)}/{sum(not r['category'].startswith('GIC') for r in npub)}")
cred = [r["name"] for r in ds if r["public"] == "credentialed"]
check("dsCred", "Sec. VI-C", "credentialed-access dataset", "MIMIC-CXR", "/".join(cred))
size = {r["name"]: r["images"] for r in ds}
check("rocov2", "Sec. VI-B", "ROCOv2 images", "79,789", size["ROCOv2"])
check("nwpu", "Sec. IX", "NWPU-Captions images", "31,500", size["NWPU-Captions"])
check("uiec", "Sec. IX", "UIEC images", "4,000", size["UIEC"])

# ---- Reported results (Sec. V-A, Tables S4, S7, S10, S15) ---------------------------------------------------
gr = D("gic_results.csv")
best = lambda reg: max((r for r in gr if r["regime"] == reg and r["C"]), key=lambda r: float(r["C"]))
check("cidOpt", "Sec. V-A", "highest CIDEr, CIDEr-optimised", "155.1 (mPLUG)", f"{best('CIDEr-opt.')['C']} ({best('CIDEr-opt.')['model'].split(' ')[0]})")
check("cidXE", "Sec. V-A", "highest CIDEr, cross-entropy only", "149.1 (PaLI-17B)", f"{best('XE')['C']} ({best('XE')['model']})")
check("m2", "Sec. V-A", "M2 Transformer CIDEr", "131.2", next(r["C"] for r in gr if r["key"] == "2020_Cornia_M2"))
clip = sorted(float(r["C"]) for r in gr if r["model"].startswith(("ClipCap", "SmallCap")))
check("clipRange", "Sec. V-A", "CIDEr of lightweight CLIP-based designs", "113-120", f"{clip[0]:.0f}-{clip[-1]:.0f}")
check("s4rows", "Table S4", "rows", 23, len(gr))
check("s7rows", "Table S7", "methods", 14, len({r["key"] for r in D("results_mic.csv")}))
oth = D("results_other.csv")
check("s10rows", "Table S10", "rows / frameworks", "8/4", f"{sum(r['table'] == 'UW' for r in oth)}/{len({r['key'] for r in oth if r['table'] == 'UW'})}")
check("s15rows", "Table S15", "rows", 4, sum(r["table"] == "VizWiz" for r in oth))

# ---- Table 1 --------------------------------------------------------------------------------------------------
sv = D("surveys.csv")
check("t1", "Table 1", "prior surveys compared", 12, len(sv))
alb = next(r for r in sv if r["authors_short"].startswith("Albadarneh"))
check("t1alb", "Table 1", "Albadarneh et al.: stylistic adaptation", "no", alb["stylistic"])

# ---- write -----------------------------------------------------------------------------------------------------
(ROOT / "results").mkdir(exist_ok=True)
with open(ROOT / "results" / "reproduced_numbers.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(checks[0])); w.writeheader(); w.writerows(checks)
bad = [c for c in checks if c["status"] != "match"]
print(f"{len(checks)} checks: {len(checks) - len(bad)} match, {len(bad)} mismatch")
for c in bad:
    print(f"  MISMATCH {c['location']}: {c['quantity']}: manuscript {c['manuscript']}, data {c['recomputed']}")
sys.exit(1 if bad else 0)
