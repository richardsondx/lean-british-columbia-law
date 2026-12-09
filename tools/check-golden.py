#!/usr/bin/env python3
"""Golden corpus check: the generator must reproduce, exactly,
the hand-written expected structure and references in golden/.

The golden files were written by hand from the raw official
XML by an agent who is not the generator's author (see
golden/README.md). This check runs the generator's own
production path (tools/generate.py collect) over the cached
documents and diffs each golden case against the record the
generator produces for that instrument. Run it on every
generator change:

    python3 tools/check-golden.py

Exit code 0 means every golden case matches exactly. Any diff
is printed in full; a failing golden case blocks completion
under the CHARTER's hard gate until the generator is fixed or
the golden file is corrected with the reason recorded in
golden/README.md. The full output is also written to
results/golden-check.txt.
"""
import glob
import importlib.util
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location(
    "generate", os.path.join(ROOT, "tools", "generate.py"))
gen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gen)


def pairs(xs):
    return [[a, b] for a, b in xs]


def main():
    out = []

    def say(s=""):
        print(s)
        out.append(s)

    groups, index, anomalies, notes = gen.collect(ROOT)
    by_chapter = {}
    for g in gen.GROUPS:
        for rec in groups[g]:
            by_chapter[rec["chapter"]] = rec

    files = sorted(glob.glob(os.path.join(ROOT, "golden", "*.json")))
    if not files:
        say("no golden files found")
        return 1
    failures = 0
    for path in files:
        with open(path) as f:
            case = json.load(f)
        name = os.path.basename(path)
        exp = case["expected"]
        rec = by_chapter.get(case["case"])
        if rec is None:
            say(f"FAIL {name}: instrument {case['case']} not in "
                f"generator output")
            failures += 1
            continue
        diffs = []
        got_sections = [{"ctx": s["ctx"], "label": s["label"],
                         "subs": s["subs"]} for s in rec["sections"]]
        if got_sections != exp["sections"]:
            diffs.append("sections differ")
            for i, (a, b) in enumerate(zip(got_sections,
                                           exp["sections"])):
                if a != b:
                    diffs.append(f"  first diff at section {i}: "
                                 f"got {a} expected {b}")
                    break
            diffs.append(f"  counts: got {len(got_sections)} "
                         f"expected {len(exp['sections'])}")
        if len(rec["sections"]) != exp["sectionCount"]:
            diffs.append(f"sectionCount: got {len(rec['sections'])} "
                         f"expected {exp['sectionCount']}")
        nsubs = sum(len(s["subs"]) for s in rec["sections"])
        if nsubs != exp["subdivisionCount"]:
            diffs.append(f"subdivisionCount: got {nsubs} "
                         f"expected {exp['subdivisionCount']}")
        if rec["defs"] != exp["defs"]:
            diffs.append(f"defs differ: got {rec['defs'][:8]}... "
                         f"expected {exp['defs'][:8]}...")
        for field, gfield in (("internalRefs", "internalRefs"),
                              ("externalRefs", "externalRefs"),
                              ("defRefs", "defRefs")):
            got = pairs([(s, t) for s, t, _ in rec[field]])
            if got != exp[gfield]:
                diffs.append(f"{field} differ: got {len(got)} "
                             f"expected {len(exp[gfield])}")
                for i, (a, b) in enumerate(zip(got, exp[gfield])):
                    if a != b:
                        diffs.append(f"  first diff at {i}: got {a} "
                                     f"expected {b}")
                        break
        for kind in ("internal", "external", "defRefs"):
            got = pairs(rec["faults"][kind])
            if got != exp["faults"][kind]:
                diffs.append(f"faults.{kind} differ: got {len(got)} "
                             f"expected {len(exp['faults'][kind])}")
                for i, (a, b) in enumerate(zip(got,
                                               exp["faults"][kind])):
                    if a != b:
                        diffs.append(f"  first diff at {i}: got {a} "
                                     f"expected {b}")
                        break
        tr = rec["tableRefs"]
        exp_tr = exp.get("tableRefs") or {}
        for kind in ("internal", "external", "defRefs"):
            got = pairs(tr[kind])
            want = exp_tr.get(kind) or []
            if got != want:
                diffs.append(f"tableRefs.{kind} differ: got "
                             f"{len(got)} expected {len(want)}")
        if diffs:
            failures += 1
            say(f"FAIL {name} ({case['case']}):")
            for d in diffs:
                say("  " + d)
        else:
            say(f"PASS {name} ({case['case']})")
    say(f"golden: {len(files) - failures}/{len(files)} cases pass")
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    with open(os.path.join(ROOT, "results", "golden-check.txt"),
              "w") as f:
        f.write("\n".join(out) + "\n")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
