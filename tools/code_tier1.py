#!/usr/bin/env python3
"""Rule-based Tier-1 coding (protocol section 6, deviation D3).

Input : data/private/records_full.csv (built from the Scopus/arXiv exports; not redistributed, see README) (tools/ingest_exports.py); rules: tools/coding_rules.yaml.
Output: data/tier1_coding.csv  (public: rec_id, year, decision, reason, subdomain, rule, task, language, style, mllm,
        cited_by — no abstracts) and a summary on stdout.
Sub-domain assignment:
  1. sub-domains whose terms occur in the TITLE; one -> assigned (rule T).
  2. several in the title -> Multi, resolved by R4 on the title: the sub-domain whose term occurs first in the
     abstract (rule T-R4); none of them in the abstract -> Unclear.
  3. none in the title -> abstract + keywords; a sub-domain needs abstract_min_hits term occurrences or one of its
     benchmark datasets (anchors); one qualifying
     sub-domain -> assigned (rule A); several -> the one with most occurrences if it has at least twice as many as the
     next, else the one occurring first in the abstract (rule A-R4).
  4. no sub-domain -> GIC if a captioning cue occurs (rule G), else Unclear.
Usage: python3 -I tools/code_tier1.py
"""
import csv, re
from collections import Counter
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
R = yaml.safe_load(open(ROOT / "tools" / "coding_rules.yaml", encoding="utf-8"))
B = r"(?<![\w-])(?:{})(?![\w-])"


def rx(terms):
    return re.compile(B.format("|".join(f"(?:{t})" for t in terms)), re.I)


SUB = {k: rx(v) for k, v in R["subdomains"].items()}
CUE = rx(R["caption_cue"])
TASK = [(k, rx(v)) for k, v in R["tasks"].items()]
MULTI = rx(R["languages"]["multilingual"])
LANGS = [(n, re.compile(B.format(n))) for n in R["languages"]["named"]]   # case-sensitive: proper nouns
LCUE = re.compile(R["languages"]["cue"], re.I)
AFF, STY = rx(R["style"]["affective"]), rx(R["style"]["stylised"])
MLLM = rx(R["mllm"])
ORDER = list(R["subdomains"])
ANCH = {k: rx(v) for k, v in R["anchors"].items()}
DAIC_TOP = {"MIC": "MIC", "RS": "RS", "UW": "UW", "MediaNews": "Media", "MediaSocial": "Media", "CHIC": "CHIC",
            "ECom": "I&E-Com", "Inspection": "I&E-Com", "Assistive": "A&S", "Safety": "A&S"}


def first_pos(pat, text):
    m = pat.search(text); return m.start() if m else 10**9


def subdomain(title, abstract, kw):
    t_hits = [k for k in ORDER if SUB[k].search(title)]
    if len(t_hits) == 1:
        return t_hits[0], "T"
    if len(t_hits) > 1:
        pos = {k: first_pos(SUB[k], abstract) for k in t_hits}
        best = min(pos.values())
        win = [k for k in t_hits if pos[k] == best]
        return (win[0], "T-R4") if best < 10**9 and len(win) == 1 else ("Unclear", "T-multi")
    body = abstract + " " + kw
    n = {k: len(SUB[k].findall(body)) for k in ORDER}
    q = {k: v for k, v in n.items() if v >= R["abstract_min_hits"] or (k in ANCH and ANCH[k].search(body))}
    if len(q) == 1:
        return next(iter(q)), "A"
    if len(q) > 1:
        s = sorted(q.items(), key=lambda kv: -kv[1])
        if s[0][1] >= 2 * s[1][1]:
            return s[0][0], "A-R4"
        pos = {k: first_pos(SUB[k], abstract) for k in q}
        return min(pos, key=pos.get), "A-R4"
    if CUE.search(title + " " + body):
        return "GIC", "G"
    return "Unclear", "none"


def language(text):
    if MULTI.search(text):
        return "multilingual"
    found = []
    for name, p in LANGS:
        for m in p.finditer(text):
            ctx = text[max(0, m.start() - R["languages"]["window"]): m.end() + R["languages"]["window"]]
            if LCUE.search(ctx):
                found.append(name); break
    if len(found) > 1:
        return "multilingual"
    return found[0] if found else "English"


def main():
    rows = [r for r in csv.DictReader(open(ROOT / "data" / "private" / "records_full.csv", encoding="utf-8"))
            if r["decision"] in ("Include", "Uncertain")]
    out = []
    for r in rows:
        title, ab, kw = r["title"] or "", r["abstract"] or "", (r["author_keywords"] or r["keywords"] or "")
        sd, rule = subdomain(title, ab, kw)
        text = f"{title} {ab} {kw}"
        task = next((k for k, p in TASK if p.search(text)), "IC")
        if r["reason"] in ("I-D", "I-M", "I-S"):
            task = {"I-D": "Dataset", "I-M": "Metric", "I-S": "Survey"}[r["reason"]]
        style = "affective" if AFF.search(title + " " + ab) else ("stylised" if STY.search(title) or
                 re.search(r"(?<![\w-])styli[sz]ed(?![\w-])", ab, re.I) else "factual")
        out.append({"rec_id": r["rec_id"], "year": r["year"], "decision": r["decision"], "reason": r["reason"],
                    "subdomain": sd, "top": DAIC_TOP.get(sd, sd), "rule": rule, "task": task,
                    "language": language(text), "style": style, "mllm": "yes" if MLLM.search(text) else "no",
                    "cited_by": r["cited_by"]})
    with (ROOT / "data" / "tier1_coding.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    n = len(out); c = Counter(o["subdomain"] for o in out); ru = Counter(o["rule"] for o in out)
    print(f"coded {n} records (Include + Uncertain)")
    for k, v in c.most_common():
        inc = sum(1 for o in out if o["subdomain"] == k and o["decision"] == "Include")
        print(f"  {k:12s} {v:5d}  (included {inc})")
    print("  Unclear share: %.1f%%" % (100 * c["Unclear"] / n), "| rules:", dict(ru))
    for fld in ("task", "language", "style", "mllm"):
        print(" ", fld, dict(Counter(o[fld] for o in out).most_common(8)))


if __name__ == "__main__":
    main()
