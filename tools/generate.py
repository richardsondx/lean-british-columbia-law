#!/usr/bin/env python3
"""Generate the BcLaw Lean library from the cached CiviX XML
documents (src-data/docs, listed in src-data/manifest.json).

Layers, kept apart in every output:

  * structure: sections (context, label) and subdivisions
    read from the XML block elements (MODEL.md rules B1-B6);
  * tagged references: bcl:link elements (external) and
    in:term uses (definition references), read from the XML
    tags (rules R1, R2);
  * extracted references: section citations read from the
    running text by pattern (rules R3, R4). This layer is
    extraction, not proof; its precision is measured in
    tools/precision.py. The Lean theorems prove the fault
    lists OF THE RECORDED DATA, in both layers.

References inside oasis:table elements are the table class:
counted and listed in results/table-refs.csv, never in the
Lean data (rule B6).

Outputs: BcLaw/Gen/*.lean (shards of instruments, each with
three kernel-checked theorems), BcLaw/Index.lean (the
instrument index), results/counts.json and the fault and
duplicate lists under results/.

Run: python3 tools/generate.py
"""
import collections
import glob
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

NS = {
    "act": "http://www.gov.bc.ca/2013/legislation/act",
    "reg": "http://www.gov.bc.ca/2013/legislation/regulation",
    "bcl": "http://www.gov.bc.ca/2013/bclegislation",
    "in": "http://www.qp.gov.bc.ca/2013/inline",
    "oasis": "http://docs.oasis-open.org/ns/oasis-exchange/table",
    "xlink": "http://www.w3.org/1999/xlink",
}
BCL = "{%s}" % NS["bcl"]
IN = "{%s}" % NS["in"]
OASIS = "{%s}" % NS["oasis"]
XLINK = "{%s}" % NS["xlink"]

SUB_KINDS = {"subsection": "ss", "paragraph": "p", "subparagraph": "sp",
             "subrule": "sr",
             "clause": "cl", "subclause": "scl"}
GROUPS = ("Acts", "Regs")
ITEM_BUDGET = 240


def norm(s):
    return re.sub(r"\s+", " ", s or "").strip()


def canon_doc(doc_id, kind):
    """Canonical instrument key of a corpus document (rule A5)."""
    if doc_id.startswith("sup"):
        return doc_id
    base = doc_id[:-len("_multi")] if doc_id.endswith("_multi") else doc_id
    if kind == "act":
        parts = base.split("_")
        if len(parts) >= 2 and len(parts[-1]) == 2 and parts[-1].isdigit():
            base = "_".join(parts[:-1])
        return base.lower()
    parts = base.split("_")
    if len(parts) >= 3 and parts[-1].isdigit():
        base = "_".join(parts[:-1])
    return base


def build_aliases(manifest):
    """Map every document id form a bcl:link may use to the
    canonical key of the instrument it names. Canonical keys
    are the stripped form of rule A5, except that documents
    whose stripped forms collide (two Acts with the same
    year-and-chapter number, e.g. SBC 1924 c. 22 and SBC
    2024 c. 22) keep their full document id as key."""
    stripped = {d["docId"]: canon_doc(d["docId"], d["kind"])
                for d in manifest}
    counts = collections.Counter(stripped.values())
    aliases = {}
    keys = {}
    for d in manifest:
        key = stripped[d["docId"]]
        if counts[key] > 1:
            key = d["docId"]
            if key.endswith("_multi"):
                key = key[:-len("_multi")]
            key = key.lower()
        keys[d["docId"]] = key
        forms = {d["docId"], key}
        base = d["docId"]
        if base.endswith("_multi"):
            base = base[:-len("_multi")]
        forms.add(base)
        parts = base.split("_")
        if len(parts) >= 2 and parts[-1].isdigit():
            forms.add("_".join(parts[:-1]))
        # Nonstandard id shapes (audit MA-5): ids with a rep/tc
        # suffix or a trailing letter (96128rep_01, 14034a) are
        # cited under their plain numeric stem. Register the
        # stem forms only when the stem is not itself a real
        # document id, so no live id is shadowed.
        stem = re.match(r"\d+", parts[0])
        if stem:
            real = {d["docId"] for d in manifest}
            for cand in (stem.group(0), stem.group(0) + "_01",
                         stem.group(0) + "_00"):
                if cand not in real:
                    forms.add(cand)
        for f in forms:
            aliases[f] = key
            aliases[f.lower()] = key
    return aliases, keys


def canon_link(href, aliases):
    """Canonicalize a bcl:link href. Returns (target, form):
    form is 'index' when the target resolved to an instrument
    key, 'tlc' for a table-of-legislative-changes document,
    'url' for an http address, 'other' otherwise. The target
    of an unresolved reference is the id as written."""
    if href.startswith("http"):
        return href, "url"
    if not href.startswith("/legislation/"):
        return href, "other"
    t = href[len("/legislation/"):]
    if "tlc" in t.lower() and not re.match(r"^\d", t):
        return t, "tlc"
    if t in aliases:
        return aliases[t], "index"
    cand = t
    if cand.endswith("_multi"):
        cand = cand[:-len("_multi")]
    parts = cand.split("_")
    tries = [cand, cand.lower()]
    if parts[0] == "00" and len(parts) >= 2:
        tries.append("_".join(parts[1:]))
        tries.append("_".join(parts[1:]).lower())
    if len(parts) >= 2 and parts[-1].isdigit():
        tries.append("_".join(parts[:-1]))
        tries.append("_".join(parts[:-1]).lower())
    if parts[0] == "00" and len(parts) >= 3 and parts[-1].isdigit():
        tries.append("_".join(parts[1:-1]).lower())
    for c in tries:
        if c in aliases:
            return aliases[c], "index"
    return t, "named"


class Instrument:
    def __init__(self, doc):
        self.doc = doc
        self.chapter = None
        self.title = ""
        self.sections = []          # {"ctx","label","subs":[...]}
        self.defs = []
        self.internal = []          # (site, target)
        self.external = []          # (site, target)
        self.defrefs = []           # (site, target)
        self.table_internal = []
        self.table_external = []
        self.table_defrefs = []
        self.anomalies = []
        self.stub = False


def elem_text(e, drop_desc=True):
    """Visible text of an element: in:desc content dropped,
    a bcl:link contributes its visible text."""
    parts = []

    def rec(x):
        if drop_desc and x.tag == IN + "desc":
            return
        if x.text:
            parts.append(x.text)
        for c in x:
            rec(c)
            if c.tail:
                parts.append(c.tail)

    rec(e)
    return norm(" ".join(parts))


def direct_num(e):
    for c in e:
        if c.tag == BCL + "num":
            return norm("".join(c.itertext()))
    return None


CIT_RE = re.compile(r"(?i)\bsections?\s+(\d+(?:\.\d+)*)\b")
QUAL_RE = re.compile(r"\s*\([^)]*\)")
NAME_RE = re.compile(
    r"(?i)^\s*,?\s*(?:respectively\s*,?\s*)?(?:of\s+the|of)\s+"
    r"([A-Z][A-Za-z0-9&'\u2019.,\-() ]*?)\s+"
    r"(Act|Regulations|Code|Charter|Rules|Bylaw|Instrument|Plan|"
    r"Regulation)\b")
THIS_RE = re.compile(r"(?i)^\s*,?\s*of\s+this\s+(Act|regulation|section)\b")
THE_ACT_RE = re.compile(r"(?i)^\s*,?\s*of\s+the\s+(Act|regulation)\b")
THAT_RE = re.compile(r"(?i)^\s*,?\s*of\s+that\s+(Act|regulation)\b")
FEDERAL_RE = re.compile(r"(?i)^\s*,?\s*of the federal\b")
FORMER_RE = re.compile(
    r"(?i)^\s*,?\s*of the former\s+(Act|regulation)\b")
NI_RE = re.compile(
    r"(?i)^\s*,?\s*of\s+(NI\s|National Instrument\b)")
CODE_RE = re.compile(r"(?i)^\s*,?\s*of the Code\b")
CODEPRACTICE_RE = re.compile(r"(?i)^\s*,?\s*of the Code of Practice\b")
LEADIN_THAT_RE = re.compile(
    r"(?i)\b(?:provisions|sections) of that\s+"
    r"(Act|regulation)\b")
LEADIN_FORMER_RE = re.compile(
    r"(?i)\b(?:provisions|sections) of the former\s+"
    r"(Act|regulation)\b")
LEADIN_PARENT_RE = re.compile(
    r"(?i)\b(?:provisions|sections) of the (?:former\s+)?(Act|regulation)\b")
ITEM_SEP_RE = re.compile(r"\s*(,|and|or|to)\s*")
NUM_RE = re.compile(r"(\d+(?:\.\d+)*)\b")
LEADIN_NAMED_RE = re.compile(
    r"(?i)\b(?:provisions|sections) of (?:the|Parts? [\d][\d\s,and]* "
    r"of the) "
    r"([A-Z][A-Za-z0-9&'\u2019.,\-() ]*?)\s+"
    r"(Act|Regulations|Code|Charter|Rules|Bylaw|Instrument|Plan|"
    r"Regulation)\b")
LEADIN_THIS_RE = re.compile(
    r"(?i)\b(?:provisions|sections) of this (Act|regulation)\b")


def expand_range(a, b):
    """Expand a range whose endpoints are integers, or share
    a dotted prefix with integer final components (6.2 to 6.4
    expands to 6.2, 6.3, 6.4); anything else yields the two
    endpoints only (rule R3)."""
    if a.isdigit() and b.isdigit():
        lo, hi = int(a), int(b)
        if 0 <= hi - lo <= 60:
            return [str(i) for i in range(lo, hi + 1)]
        return [a, b]
    if "." in a and "." in b:
        pa, sa = a.rsplit(".", 1)
        pb, sb = b.rsplit(".", 1)
        if pa == pb and sa.isdigit() and sb.isdigit():
            lo, hi = int(sa), int(sb)
            if 0 <= hi - lo <= 60:
                return [f"{pa}.{i}" for i in range(lo, hi + 1)]
    return [a, b]


RULE_CIT_RE = re.compile(r"(?i)\brules?\s+(\d+(?:[.\-]\d+)*)\b")
RULE_CONT_RE = re.compile(
    r"\s*(?:,|;|\bor\b|\band\b)\s*(?:rules?\s+)?"
    r"(\d+(?:[.\-]\d+)*)\b")


def extract_rule_citations(text):
    """Citations of the form "rule 7-1" in a court-rules
    instrument, whose numbered unit is the rule (audit MA-1).
    Lists are followed through bare continuations; ranges
    record their endpoints only. A citation followed by a
    named-instrument phrase or by "of the Act" is not
    internal and is dropped, on the same rules as section
    citations."""
    out = []
    i = 0
    while True:
        m = RULE_CIT_RE.search(text, i)
        if not m:
            return out
        labels = [m.group(1)]
        pos = m.end()
        while True:
            q = QUAL_RE.match(text, pos)
            if q:
                pos = q.end()
                continue
            c = RULE_CONT_RE.match(text, pos)
            if c and not re.match(r"(?i)\s*(?:,|;)?\s*of\b",
                                  text[pos:pos + 12]):
                labels.append(c.group(1))
                pos = c.end()
                continue
            break
        rest = text[pos:pos + 120]
        bracket = re.match(r"\s*,?\s*\[[^\]]*\]\s*", rest)
        if bracket:
            rest = rest[bracket.end():]
        if NAME_RE.match(rest) or (FEDERAL_RE.match(rest) or FORMER_RE.match(rest) or NI_RE.match(rest)) or \
                THAT_RE.match(rest) or THE_ACT_RE.match(rest):
            i = max(pos, m.end())
            continue
        for lab in labels:
            out.append(("internal", lab))
        i = max(pos, m.end())


def extract_citations(text, in_reg=False, is_code=False,
                       has_rules=False):
    """All section citations in one text block, classified.
    Returns a list of (kind, value): ('internal', label),
    ('named', (name, kindword)), ('parent', None),
    ('that', None). Subsection-only citations yield nothing.
    A lead-in that names another instrument's provisions sets
    the default for later bare citations near it in the block
    (the list trap in MODEL.md rule R3); a lead-in naming
    this instrument confirms the internal default. The
    default reaches 2000 characters past the lead-in."""
    leadins = []
    for m in LEADIN_NAMED_RE.finditer(text):
        if m.group(1)[0].isupper():
            leadins.append((m.start(), ("named", (norm(m.group(1)),
                                                  m.group(2)))))
    for m in LEADIN_THIS_RE.finditer(text):
        leadins.append((m.start(), ("this", None)))
    if in_reg:
        for m in LEADIN_PARENT_RE.finditer(text):
            leadins.append((m.start(), ("parent", None)))
    for m in LEADIN_THAT_RE.finditer(text):
        # "provisions of that Act: section 5; section 12; ..."
        leadins.append((m.start(), ("parent", None)))
    for m in LEADIN_FORMER_RE.finditer(text):
        # "sections of the former Act" names the predecessor
        # instrument in an Act as much as in a regulation
        leadins.append((m.start(), ("parent", None)))
    leadins.sort()
    out = []
    i = 0
    li = 0
    default = None
    lead_pos = None
    while True:
        m = CIT_RE.search(text, i)
        if not m:
            break
        while li < len(leadins) and leadins[li][0] < m.start():
            lead_pos, default = leadins[li]
            li += 1
        labels = [m.group(1)]
        pos = m.end()
        while True:
            q = QUAL_RE.match(text, pos)
            if not q:
                break
            pos = q.end()
        while True:
            sep = ITEM_SEP_RE.match(text, pos)
            if not sep:
                break
            after = sep.end()
            kw = re.match(r"(?i)sections?\s+", text[after:after + 10])
            if kw:
                after += kw.end()
            q = QUAL_RE.match(text, after)
            if q:  # "(5) or (6)": qualifier-only item, same label
                pos = q.end()
                while True:  # stacked qualifiers: "(2) (a) or (b)"
                    q = QUAL_RE.match(text, pos)
                    if not q:
                        break
                    pos = q.end()
                continue
            nm = NUM_RE.match(text, after)
            if not nm:
                break
            if text[nm.end():nm.end() + 1] == "/" or \
                    re.match(r"\s+\d+/", text[nm.end():nm.end() + 5]):
                break  # a fraction like 1 1/2: not a list item
            if sep.group(1) == "to":
                labels = labels[:-1] + expand_range(labels[-1],
                                                    nm.group(1))
            else:
                labels.append(nm.group(1))
            pos = nm.end()
            while True:
                q = QUAL_RE.match(text, pos)
                if not q:
                    break
                pos = q.end()
        while True:  # trailing qualifiers after the last item,
            q = QUAL_RE.match(text, pos)  # "(2) (b) of the X Act"
            if not q:
                break
            pos = q.end()
        rest = text[pos:pos + 120]
        bracket = re.match(r"\s*,?\s*\[[^\]]*\]\s*", rest)
        if bracket:  # an editorial bracket between the citation
            rest = rest[bracket.end():]  # and its instrument phrase
        intervene = re.match(
            r"\s*,\s*(?:and|or|except)\s+sections?\s+", rest)
        if intervene:  # a second citation intervenes before the
            # shared instrument phrase: "sections 34 and 35, and
            # section 37 (3), of the Adult Guardianship Act"
            p = intervene.end()
            nm2 = re.match(r"\d+(?:\.\d+)*", rest[p:])
            if nm2:
                p += nm2.end()
                while True:
                    q = QUAL_RE.match(rest, p)
                    if not q:
                        break
                    p = q.end()
                rest = rest[p:]
        if m.group(0)[0] == "S" and \
                re.match(r",\s*[A-Z]", text[pos:pos + 3]):
            i = max(pos, m.end())  # a land description, not a
            continue               # citation (precision sample)
        if (FEDERAL_RE.match(rest) or FORMER_RE.match(rest) or NI_RE.match(rest)) or CODEPRACTICE_RE.match(rest) or \
                (CODE_RE.match(rest) and not is_code):
            out.append(("that", None))
            i = max(pos, m.end())
            continue
        sched = re.match(r"(?i)^\s*,?\s*of Schedule\s+(\d+)\b",
                         rest)
        if sched and re.match(r"(?i)^\s*,?\s*of\s+(the|that)\b",
                              rest[sched.end():]):
            sched = None  # the schedule belongs to another
            # instrument ("of Schedule 1 of the X Regulation")
        if sched:
            for lab in labels:
                out.append(("internal", f"sch{sched.group(1)}:{lab}"))
            i = max(pos, m.end())
            continue
        named = NAME_RE.match(rest)
        if named and not named.group(1)[0].isupper():
            named = None
        if named:
            out.append(("named", (norm(named.group(1)),
                                  named.group(2))))
        elif THIS_RE.match(rest):
            for lab in labels:
                out.append(("internal", lab))
        elif THE_ACT_RE.match(rest):
            out.append(("parent", None))
        elif THAT_RE.match(rest):
            out.append(("that", None))
        elif default is not None and lead_pos is not None \
                and m.start() - lead_pos <= 2000:
            if default[0] == "named":
                out.append(("named", default[1]))
            elif default[0] == "parent":
                out.append(("parent", None))
            else:
                for lab in labels:
                    out.append(("internal", lab))
        else:
            for lab in labels:
                out.append(("internal", lab))
        i = max(pos, m.end())
    if has_rules:
        out.extend(extract_rule_citations(text))
    return out


def parse_doc(inst, root, aliases):
    """Fill an Instrument record from a parsed CiviX document,
    applying MODEL.md rules B1-B7, T1-T6, R1-R3."""
    doc = inst.doc
    t = root.find("act:title", NS) if doc["kind"] == "act" \
        else root.find("reg:title", NS)
    inst.title = norm("".join(t.itertext())) if t is not None else ""
    contents = [e for e in root.iter() if e.tag in
                ("{%s}content" % NS["act"], "{%s}content" % NS["reg"])]
    if not contents:
        inst.stub = True
        return  # a stub: no sections, no references (rule A4)
    sched_count = [0]
    has_rules = any(e.tag == BCL + "rule" for e in root.iter())
    state = {"section": None, "ctx": "body", "pending": []}

    def site():
        if state["section"] is not None:
            s = state["section"]
            return f'{s["ctx"]}:{s["label"]}'
        return "frontmatter" if state["ctx"] == "body" \
            else f'{state["ctx"]}:frontmatter'

    def add_citations(text, in_table):
        for kind, val in extract_citations(
                text, in_reg=(doc["kind"] == "reg"),
                is_code=inst.title.rstrip().endswith("Code"),
                has_rules=has_rules):
            if kind == "internal":
                (inst.table_internal if in_table else inst.internal) \
                    .append((site(), val))
            # 'named', 'parent', 'that' are classifications only:
            # never internal, never recorded (rules R3, R4).

    def handle_link(e, in_table):
        href = e.get(XLINK + "href") or ""
        target, form = canon_link(href, aliases)
        if form == "other":
            inst.anomalies.append(f"link with unhandled href {href!r}")
            return
        (inst.table_external if in_table else inst.external) \
            .append((site(), target))

    def handle_term(e, in_table):
        term = norm("".join(e.itertext())).lower()
        if term:
            (inst.table_defrefs if in_table else inst.defrefs) \
                .append((site(), term))

    def walk_text_block(e, in_table, in_def):
        """One bcl:text: tagged children are recorded at once;
        the visible text is buffered and scanned for citations
        when its unit (a section, or a frontmatter region)
        closes, so a lead-in and the list it governs, and a
        citation split across blocks, are read together."""
        for sub in e.iter():
            if sub is e:
                continue
            if sub.tag == BCL + "link":
                handle_link(sub, in_table)
            elif sub.tag == IN + "term" and not in_def:
                handle_term(sub, in_table)
        if in_table:
            add_citations(elem_text(e), True)
        else:
            state["pending"].append(elem_text(e))

    def flush_pending():
        if state["pending"]:
            add_citations(" ".join(state["pending"]), False)
            state["pending"] = []

    def walk(e, in_table=False, in_def=False):
        tag = e.tag
        if tag == IN + "desc" or tag == BCL + "marginalnote":
            return  # editorial apparatus (rule B7)
        if tag == "{%s}provisionsnote" % NS["reg"] or \
                tag == "{%s}provisionsnote" % NS["act"]:
            return  # editorial note (rule B7)
        if tag == OASIS + "table":
            in_table = True
        if tag == BCL + "schedule":
            flush_pending()
            sched_count[0] += 1
            prev_ctx, prev_sec = state["ctx"], state["section"]
            state["ctx"] = f"sch{sched_count[0]}"
            state["section"] = None
            for c in e:
                walk(c, in_table, in_def)
            flush_pending()
            state["ctx"], state["section"] = prev_ctx, prev_sec
            return
        if tag in (BCL + "section", BCL + "rule") and not in_table:
            flush_pending()
            label = direct_num(e)
            if not label:
                label = ""
                inst.anomalies.append(
                    f"{tag[len(BCL):]} with no bcl:num in ctx "
                    f"{state['ctx']}")
            sec = {"ctx": state["ctx"], "label": label, "subs": []}
            inst.sections.append(sec)
            prev = state["section"]
            state["section"] = sec
            for c in e:
                walk(c, in_table, in_def)
            flush_pending()
            state["section"] = prev
            return
        if tag == BCL + "definition" and not in_table and not in_def:
            terms = [x for x in e.iter(IN + "term")]
            if terms:
                term = norm("".join(terms[0].itertext())).lower()
                if state["section"] is not None:
                    state["section"]["subs"].append(f"def:{term}")
                inst.defs.append(term)
            else:
                inst.anomalies.append(
                    "definition with no in:term (continuation item)")
            for c in e:
                walk(c, in_table, True)
            return
        if not in_table and tag.startswith(BCL) and \
                tag[len(BCL):] in SUB_KINDS:
            num = direct_num(e)
            if num:
                if state["section"] is not None:
                    state["section"]["subs"].append(
                        f"{SUB_KINDS[tag[len(BCL):]]}:({num})")
            else:
                inst.anomalies.append(
                    f"{tag[len(BCL):]} with no bcl:num in section "
                    f"{site()}")
            for c in e:
                walk(c, in_table, in_def)
            return
        if tag == BCL + "link":
            handle_link(e, in_table)
            return
        if tag == IN + "term" and not in_def:
            handle_term(e, in_table)
            return
        if tag == BCL + "text":
            walk_text_block(e, in_table, in_def)
            return
        if in_table and tag == OASIS + "line":
            add_citations(elem_text(e), True)
            for sub in e.iter():
                if sub.tag == BCL + "link":
                    handle_link(sub, True)
                elif sub.tag == IN + "term":
                    handle_term(sub, True)
            return
        for c in e:
            walk(c, in_table, in_def)

    for content in contents:
        state["section"] = None
        state["ctx"] = "body"
        state["pending"] = []
        for c in content:
            walk(c)
        flush_pending()


def target_ctx(target, site_ctx):
    if ":" in target:
        return target.split(":", 1)[0]
    return site_ctx


def compute_faults(rec, index):
    """Mirror of BcLaw/Basic.lean: the fault lists of one
    instrument record, and the position triples used in the
    Lean data."""
    ids = [(s["ctx"], s["label"]) for s in rec["sections"]]
    idset = {}
    for i, p in enumerate(ids):
        idset.setdefault(p, i)
    idxpos = {}
    for i, c in enumerate(index):
        idxpos.setdefault(c, i)
    defpos = {}
    for i, d in enumerate(rec["defs"]):
        defpos.setdefault(d, i)

    def site_ctx(site):
        return site.split(":", 1)[0] if ":" in site else "body"

    def pair(target, sctx):
        if ":" in target:
            c, l = target.split(":", 1)
            return (c, l)
        return (sctx, target)

    internal, ifaults = [], []
    for site, target in rec["internalRefs"]:
        p = pair(target, site_ctx(site))
        pos = idset.get(p, len(ids))
        internal.append((site, target, pos))
        if pos == len(ids):
            ifaults.append((site, target))
    external, efaults = [], []
    for site, target in rec["externalRefs"]:
        pos = idxpos.get(target, len(index))
        external.append((site, target, pos))
        if pos == len(index):
            efaults.append((site, target))
    defrefs, dfaults = [], []
    for site, target in rec["defRefs"]:
        pos = defpos.get(target, len(rec["defs"]))
        defrefs.append((site, target, pos))
        if pos == len(rec["defs"]):
            dfaults.append((site, target))
    rec["internalRefs"] = internal
    rec["externalRefs"] = external
    rec["defRefs"] = defrefs
    rec["faults"] = {"internal": ifaults, "external": efaults,
                     "defRefs": dfaults}
    return rec


def collect(root):
    man = json.load(open(os.path.join(root, "src-data",
                                      "manifest.json")))
    manifest = man["documents"]
    aliases, doc_keys = build_aliases(manifest)
    index = []
    records = []
    anomalies = []
    seen_keys = {}
    for d in manifest:
        key = doc_keys[d["docId"]]
        if key in seen_keys:
            anomalies.append(
                f"canonical key collision: {d['docId']} and "
                f"{seen_keys[key]} both map to {key}")
        seen_keys[key] = d["docId"]
        path = os.path.join(root, "src-data", "docs",
                            d["docId"] + ".xml")
        inst = Instrument(d)
        inst.chapter = key
        try:
            tree = ET.parse(path)
        except Exception as e:  # noqa: BLE001
            anomalies.append(f"{d['docId']}: XML parse error {e}")
            continue
        parse_doc(inst, tree.getroot(), aliases)
        index.append(key)
        records.append({
            "chapter": key, "docId": d["docId"], "kind": d["kind"],
            "how": d["how"], "title": inst.title,
            "sections": inst.sections, "defs": inst.defs,
            "internalRefs": inst.internal,
            "externalRefs": inst.external, "defRefs": inst.defrefs,
            "stub": inst.stub,
            "tableRefs": {"internal": inst.table_internal,
                          "external": inst.table_external,
                          "defRefs": inst.table_defrefs},
            "anomalies": inst.anomalies,
        })
        anomalies += [f"{key}: {a}" for a in inst.anomalies]
    for rec in records:
        compute_faults(rec, index)
    groups = {g: [] for g in GROUPS}
    for rec in records:
        groups["Acts" if rec["kind"] == "act" else "Regs"].append(rec)
    return groups, index, anomalies, man["notes"]


def esc(s):
    return (s.replace("\\", "\\\\").replace('"', '\\"')
             .replace("\n", " ").replace("\r", " "))


def lean_str(s):
    return '"' + esc(s) + '"'


def lean_str_list(xs):
    return "[" + ", ".join(lean_str(x) for x in xs) + "]"


def lean_pairs(xs):
    return "[" + ", ".join(f"({lean_str(a)}, {lean_str(b)})"
                           for a, b in xs) + "]"


CHUNK = 250


def chunked(name, items, render):
    if len(items) <= CHUNK:
        return [], render[0](items)
    lines, names = [], []
    for ci in range(0, len(items), CHUNK):
        nm = f"{name}_{ci // CHUNK}"
        lines.append(f"def {nm} : {render[1]} := "
                     f"{render[0](items[ci:ci + CHUNK])}")
        names.append(nm)
    return lines, " ++ ".join(names)


def lean_triples(xs):
    return "[" + ", ".join("(%s, %s, %d)" % (lean_str(a), lean_str(b), n)
                           for a, b, n in xs) + "]"


def lean_instr(rec, idx):
    lines = []
    sec_chunks, cur, cur_items = [], [], 0
    for s in rec["sections"]:
        item = "{ ctx := %s, label := %s, subs := %s }" % (
            lean_str(s["ctx"]), lean_str(s["label"]),
            lean_str_list(s["subs"]))
        w = 1 + len(s["subs"])
        if cur and cur_items + w > ITEM_BUDGET:
            sec_chunks.append(cur)
            cur, cur_items = [], 0
        cur.append(item)
        cur_items += w
    if cur:
        sec_chunks.append(cur)
    if len(sec_chunks) <= 1:
        sec_expr = "[" + ", ".join(sec_chunks[0] if sec_chunks else []) + "]"
    else:
        names = []
        for ci, ch in enumerate(sec_chunks):
            nm = f"instr_{idx}_sections_{ci}"
            lines.append("def %s : List Section := [%s]"
                         % (nm, ", ".join(ch)))
            names.append(nm)
        sec_expr = " ++ ".join(names)
    trip_type = "List (String × String × Nat)"
    l2, defs_expr = chunked(f"instr_{idx}_defs", rec["defs"],
                            (lean_str_list, "List String"))
    lines += l2
    l2, int_expr = chunked(f"instr_{idx}_internalRefs",
                           rec["internalRefs"], (lean_triples, trip_type))
    lines += l2
    l2, defr_expr = chunked(f"instr_{idx}_defRefs", rec["defRefs"],
                            (lean_triples, trip_type))
    lines += l2
    l2, ext_expr = chunked(f"instr_{idx}_externalRefs",
                           rec["externalRefs"], (lean_triples, trip_type))
    lines += l2
    lines.append(
        "def instr_%d : Instr := { chapter := %s, title := %s, "
        "sections := %s, defs := %s, internalRefs := %s, "
        "externalRefs := %s, defRefs := %s }"
        % (idx, lean_str(rec["chapter"]), lean_str(rec["title"]),
           sec_expr, defs_expr, int_expr, ext_expr, defr_expr))
    return "\n".join(lines)


def weight(rec):
    nsubs = sum(len(s["subs"]) for s in rec["sections"])
    nrefs = len(rec["internalRefs"]) + len(rec["externalRefs"]) \
        + len(rec["defRefs"])
    return 30 * len(rec["sections"]) + nsubs + 15 * nrefs + 200


def ext_breakdown(target):
    if target.startswith("http"):
        return "url"
    if "tlc" in target.lower() and not target[0].isdigit():
        return "tlc"
    return "namedNotInIndex"


def emit(groups, index, anomalies, notes, root):
    os.makedirs(os.path.join(root, "Gen"), exist_ok=True)
    os.makedirs(os.path.join(root, "results"), exist_ok=True)
    chapters = index
    with open(os.path.join(root, "BcLaw", "Index.lean"), "w") as f:
        f.write("/-! Generated by tools/generate.py from the BC Laws\n"
                "    CiviX instrument index (statreg collection). "
                "Do not edit by hand. -/\n")
        f.write("namespace BcLaw\n\n")
        chunks = [chapters[i:i + 400]
                  for i in range(0, len(chapters), 400)]
        for ci, chunk in enumerate(chunks):
            f.write(f"def chaptersPart{ci} : List String :=\n"
                    f"  {lean_str_list(chunk)}\n\n")
        joined = f"chaptersPart{len(chunks) - 1}" if chunks else "[]"
        for ci in range(len(chunks) - 2, -1, -1):
            joined = f"chaptersPart{ci} ++ ({joined})"
        f.write(f"def chapters : List String :=\n  {joined}\n\n")
        f.write("end BcLaw\n")
    results = {"instruments": {}, "sections": 0, "subdivisions": 0,
               "internalRefs": 0, "externalRefs": 0, "defRefs": 0,
               "tableRefs": {"internal": 0, "external": 0, "defRefs": 0,
                             "total": 0},
               "faults": {"internal": 0, "external": 0, "defRefs": 0,
                          "duplicates": 0,
                          "externalBreakdown": {"url": 0, "tlc": 0,
                                                "namedNotInIndex": 0}},
               "stubs": 0,
               "anomalies": len(anomalies)}
    fault_rows = {"internal": [], "external": [], "defRefs": []}
    table_rows, dup_rows = [], []
    gid = 0
    shard_files = []
    for gname in GROUPS:
        recs = groups[gname]
        results["instruments"][gname.lower()] = len(recs)
        shards, cur, curw = [], [], 0
        for rec in recs:
            w = weight(rec)
            if cur and curw + w > 120000:
                shards.append(cur)
                cur, curw = [], 0
            cur.append(rec)
            curw += w
        if cur:
            shards.append(cur)
        for si, shard in enumerate(shards, 1):
            name = f"{gname.lower()}-{si:02d}"
            lines = [f"-- Generated shard {name} by tools/generate.py. "
                     "Do not edit by hand.",
                     "import BcLaw.Basic", "import BcLaw.Index", "",
                     "set_option maxRecDepth 8192",
                     "set_option maxHeartbeats 0", "",
                     "namespace BcLaw.Gen", ""]
            for rec in shard:
                gid += 1
                fi = rec["faults"]["internal"]
                fe = rec["faults"]["external"]
                fd = rec["faults"]["defRefs"]
                lines.append(lean_instr(rec, gid))
                nrefs = len(rec["internalRefs"])
                nsec = len(rec["sections"])
                if nrefs * nsec > 1500000:
                    # A single decide over the whole reference
                    # list runs out of memory in the kernel at
                    # this scale (refs x sections); state the
                    # check in chunks and join with the append
                    # lemma (BcLaw.Basic.internalFaultsFor).
                    cs = max(100, 500000 // max(1, nsec))
                    ids = [(s["ctx"], s["label"])
                           for s in rec["sections"]]

                    def _pair(site, target):
                        if ":" in target:
                            return tuple(target.split(":", 1))
                        ctx = site.split(":", 1)[0] \
                            if ":" in site else "body"
                        return (ctx, target)

                    chunks = [rec["internalRefs"][i:i + cs]
                              for i in range(0, nrefs, cs)]
                    names = []
                    for k, ch in enumerate(chunks):
                        nm = f"instr_{gid}_irefs_{k}"
                        names.append(nm)
                        lines.append(
                            f"def {nm} : List (String × String "
                            f"× Nat) := {lean_triples(ch)}")
                        cf = [(s2, t2) for (s2, t2, p2) in ch
                              if not (p2 < len(ids)
                                      and ids[p2] == _pair(s2, t2))]
                        lines.append(
                            f"theorem instr_{gid}_internal_{k} : "
                            f"internalFaultsFor (sectionIds "
                            f"instr_{gid}) {nm} = {lean_pairs(cf)} "
                            f":= by decide")
                    proof = [
                        f"theorem instr_{gid}_internal : "
                        f"internalFaults instr_{gid} = "
                        f"{lean_pairs(fi)} := by",
                        f"  have h : instr_{gid}.internalRefs = "
                        f"{' ++ '.join(names)} := rfl",
                        f"  show internalFaultsFor (sectionIds "
                        f"instr_{gid}) instr_{gid}.internalRefs = _",
                        "  rw [h]"]
                    for _ in range(len(chunks) - 1):
                        proof.append(
                            "  rw [internalFaultsFor_append]")
                    for k in range(len(chunks)):
                        proof.append(
                            f"  rw [instr_{gid}_internal_{k}]")
                    proof.append("  rfl")
                    lines.append("\n".join(proof))
                else:
                    lines.append(
                        f"theorem instr_{gid}_internal : "
                        f"internalFaults instr_{gid} = "
                        f"{lean_pairs(fi)} := by decide")
                lines.append(
                    f"theorem instr_{gid}_external : externalFaults "
                    f"chapters instr_{gid} = {lean_pairs(fe)} := by decide")
                lines.append(
                    f"theorem instr_{gid}_defrefs : defRefFaults "
                    f"instr_{gid} = {lean_pairs(fd)} := by decide")
                lines.append("")
                if rec.get("stub"):
                    results["stubs"] += 1
                results["sections"] += len(rec["sections"])
                results["subdivisions"] += sum(
                    len(s["subs"]) for s in rec["sections"])
                results["internalRefs"] += len(rec["internalRefs"])
                results["externalRefs"] += len(rec["externalRefs"])
                results["defRefs"] += len(rec["defRefs"])
                results["faults"]["internal"] += len(fi)
                results["faults"]["external"] += len(fe)
                results["faults"]["defRefs"] += len(fd)
                for _site, tgt in fe:
                    results["faults"]["externalBreakdown"][
                        ext_breakdown(tgt)] += 1
                tr = rec["tableRefs"]
                for kind in ("internal", "external", "defRefs"):
                    rows = tr[kind]
                    results["tableRefs"][kind] += len(rows)
                    results["tableRefs"]["total"] += len(rows)
                    for s2, t2 in rows:
                        table_rows.append([gname.lower(), rec["chapter"],
                                           s2, kind, t2])
                for kind, fl in (("internal", fi), ("external", fe),
                                 ("defRefs", fd)):
                    for s2, t2 in fl:
                        fault_rows[kind].append(
                            [gname.lower(), rec["chapter"], s2, t2])
                seen, dups = set(), set()
                for s in rec["sections"]:
                    k = (s["ctx"], s["label"])
                    if k in seen and s["label"]:
                        dups.add(k)
                    seen.add(k)
                for ctx, lab in sorted(dups):
                    dup_rows.append([gname.lower(), rec["chapter"],
                                     f"{ctx}:{lab}"])
                results["faults"]["duplicates"] += len(dups)
            lines.append("end BcLaw.Gen")
            path = os.path.join(root, "Gen", name + ".lean")
            with open(path, "w") as f:
                f.write("\n".join(lines) + "\n")
            shard_files.append(path)
    results["instruments"]["total"] = len(chapters)
    results["shards"] = len(shard_files)
    with open(os.path.join(root, "results", "counts.json"), "w") as f:
        json.dump(results, f, indent=1, ensure_ascii=False)
    with open(os.path.join(root, "results", "anomalies.json"), "w") as f:
        json.dump({"generator": anomalies, "crawlNotes": notes},
                  f, indent=1, ensure_ascii=False)
    for kind, rows in fault_rows.items():
        with open(os.path.join(root, "results",
                               f"faults-{kind}.csv"), "w") as f:
            f.write("group,chapter,site,target\n")
            for r in rows:
                f.write(",".join('"%s"' % x.replace('"', '""')
                                 for x in r) + "\n")
    with open(os.path.join(root, "results", "duplicates.csv"), "w") as f:
        f.write("group,chapter,designation\n")
        for r in dup_rows:
            f.write(",".join('"%s"' % x.replace('"', '""')
                             for x in r) + "\n")
    with open(os.path.join(root, "results", "table-refs.csv"), "w") as f:
        f.write("group,chapter,site,kind,target\n")
        for r in table_rows:
            f.write(",".join('"%s"' % x.replace('"', '""')
                             for x in r) + "\n")
    print(json.dumps(results, indent=1, ensure_ascii=False))
    return results


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    groups, index, anomalies, notes = collect(root)
    with open(os.path.join(root, "src-data", "cache.json"), "w") as f:
        json.dump({"groups": groups, "index": index,
                   "anomalies": anomalies, "notes": notes},
                  f, ensure_ascii=False)
    print(f"collected {len(index)} instruments, "
          f"{len(anomalies)} anomalies", file=sys.stderr)
    emit(groups, index, anomalies, notes, root)


if __name__ == "__main__":
    main()
