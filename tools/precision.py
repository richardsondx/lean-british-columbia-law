#!/usr/bin/env python3
"""Precision measurement for the extracted reference layer
(MODEL.md rule R3): internal references are extracted from
running text by pattern, not tagged in the XML, so the
extraction's precision is measured on a hand-judged sample.

    python3 tools/precision.py sample   # draw the sample
    python3 tools/precision.py score    # score the verdicts

`sample` draws a seeded random sample of extracted internal
references from src-data/cache.json and writes each with the
citing section's text (a window around the citation) to
src-data/precision-sample.json. A reader then judges each
item by hand: is the recorded (site, target) a true citation
of that section of the same instrument, in the raw XML?
Verdicts go in src-data/precision-verdicts.json as
{"<n>": {"verdict": "correct"|"wrong", "note": "..."}}.
`score` computes the precision and writes
results/precision.json with the wrong items listed.
"""
import json
import os
import random
import re
import sys
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NS = {"bcl": "http://www.gov.bc.ca/2013/bclegislation"}
BCL = "{%s}" % NS["bcl"]
SEED = 20261209
N = 120


def section_texts(doc_id):
    """Map (ctx, label) -> joined bcl:text of the section, and
    frontmatter regions, from the raw XML, following the
    generator's own reading rules."""
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "generate", os.path.join(ROOT, "tools", "generate.py"))
    gen = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gen)
    root = ET.parse(os.path.join(ROOT, "src-data", "docs",
                                 doc_id + ".xml")).getroot()
    out = {}
    sched = [0]

    def walk(e, ctx, sec, buf):
        tag = e.tag
        if tag == BCL + "schedule":
            sched[0] += 1
            for c in e:
                walk(c, f"sch{sched[0]}", None, buf)
            return
        if tag == BCL + "section":
            num = gen.direct_num(e)
            lab = num if num is not None else ""
            texts = []
            for t in e.iter(BCL + "text"):
                texts.append(gen.elem_text(t))
            out[(ctx, lab)] = " ".join(texts)
            return
        for c in e:
            walk(c, ctx, sec, buf)

    contents = [e for e in root.iter() if e.tag in
                ("{http://www.gov.bc.ca/2013/legislation/act}content",
                 "{http://www.gov.bc.ca/2013/legislation/regulation}"
                 "content")]
    for content in contents:
        sched[0] = 0
        texts = []
        for t in content.iter(BCL + "text"):
            pass
        walk(content, "body", None, texts)
    return out


def sample():
    cache = json.load(open(os.path.join(ROOT, "src-data",
                                        "cache.json")))
    man = {d["docId"]: d for d in json.load(open(
        os.path.join(ROOT, "src-data", "manifest.json")))["documents"]}
    key2doc = {}
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "generate", os.path.join(ROOT, "tools", "generate.py"))
    gen = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gen)
    aliases, doc_keys = gen.build_aliases(
        json.load(open(os.path.join(ROOT, "src-data",
                                    "manifest.json")))["documents"])
    for doc_id, key in doc_keys.items():
        key2doc.setdefault(key, doc_id)
    all_refs = []
    for g in cache["groups"].values():
        for rec in g:
            for site, target, _pos in rec["internalRefs"]:
                all_refs.append((rec["chapter"], site, target))
    rng = random.Random(SEED)
    picks = rng.sample(all_refs, N)
    items = []
    text_cache = {}
    for i, (chapter, site, target) in enumerate(picks):
        doc_id = key2doc[chapter]
        if doc_id not in text_cache:
            text_cache[doc_id] = section_texts(doc_id)
        ctx, _, lab = site.partition(":")
        text = text_cache[doc_id].get((ctx, lab), "")
        win = ""
        m = re.search(r"(?i)sections?\s+[^.;]{0,60}?\b"
                      + re.escape(target) + r"\b", text)
        if m:
            win = text[max(0, m.start() - 200):m.end() + 200]
        elif text:
            j = text.find(target)
            win = text[max(0, j - 220):j + 220] if j >= 0 else text[:440]
        items.append({"n": i, "chapter": chapter, "docId": doc_id,
                      "site": site, "target": target,
                      "context": win})
    with open(os.path.join(ROOT, "src-data",
                           "precision-sample.json"), "w") as f:
        json.dump({"seed": SEED, "population": len(all_refs),
                   "items": items}, f, indent=1, ensure_ascii=False)
    print(f"sample: {len(items)} of {len(all_refs)} extracted "
          f"internal references (seed {SEED})")


def score():
    sample = json.load(open(os.path.join(ROOT, "src-data",
                                         "precision-sample.json")))
    verdicts = json.load(open(os.path.join(ROOT, "src-data",
                                           "precision-verdicts.json")))
    wrong = []
    correct = 0
    for item in sample["items"]:
        v = verdicts.get(str(item["n"]))
        if v is None:
            print(f"missing verdict for item {item['n']}")
            return 1
        if v["verdict"] == "correct":
            correct += 1
        else:
            wrong.append({**item, "note": v.get("note", "")})
    n = len(sample["items"])
    out = {"layer": "extracted internal references (rule R3)",
           "population": sample["population"], "sample": n,
           "seed": sample["seed"], "correct": correct,
           "wrong": len(wrong),
           "precision": round(correct / n, 4) if n else None,
           "wrongItems": wrong}
    with open(os.path.join(ROOT, "results", "precision.json"),
              "w") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    print(f"precision: {correct}/{n} = {out['precision']}")
    return 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "sample"
    if cmd == "sample":
        sample()
    elif cmd == "score":
        sys.exit(score())
