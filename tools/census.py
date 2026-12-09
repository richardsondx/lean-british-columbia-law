#!/usr/bin/env python3
"""Census of the cached CiviX corpus: element and attribute
vocabulary, root kinds, stub documents, link target forms.
Writes src-data/census.json and prints a summary. Used to write
MODEL.md from evidence, and by the model audit."""
import collections, glob, json, os, re, sys
import xml.etree.ElementTree as ET

SRC = os.path.join(os.path.dirname(__file__), "..", "src-data")
NS = {"act": "http://www.gov.bc.ca/2013/legislation/act",
      "reg": "http://www.gov.bc.ca/2013/legislation/regulation",
      "bcl": "http://www.gov.bc.ca/2013/bclegislation",
      "in": "http://www.qp.gov.bc.ca/2013/inline",
      "oasis": "http://docs.oasis-open.org/ns/oasis-exchange/table",
      "xlink": "http://www.w3.org/1999/xlink"}


def local(tag):
    if tag.startswith("{"):
        uri, name = tag[1:].split("}", 1)
        for p, u in NS.items():
            if u == uri:
                return f"{p}:{name}"
        return name
    return tag


def main():
    elems = collections.Counter()
    attrs = collections.defaultdict(collections.Counter)
    roots = collections.Counter()
    stubs, errors, sizes = [], [], []
    link_forms = collections.Counter()
    term_in_def = collections.Counter()
    docs = sorted(glob.glob(os.path.join(SRC, "docs", "*.xml")))
    for path in docs:
        docid = os.path.basename(path)[:-4]
        sizes.append(os.path.getsize(path))
        try:
            root = ET.parse(path).getroot()
        except Exception as e:  # noqa: BLE001
            errors.append((docid, str(e)))
            continue
        roots[(local(root.tag), root.get("status"))] += 1
        has_content = any(local(e.tag) in ("act:content", "reg:content")
                          for e in root.iter())
        if not has_content:
            stubs.append(docid)
        for e in root.iter():
            name = local(e.tag)
            elems[name] += 1
            for a in e.attrib:
                attrs[name][local(a)] += 1
            if name == "bcl:link":
                href = e.get("{http://www.w3.org/1999/xlink}href") or ""
                if href.startswith("/legislation/"):
                    t = href[len("/legislation/"):]
                    form = re.sub(r"\d", "9", t)
                    link_forms[form] += 1
                elif href.startswith("http"):
                    link_forms["http"] += 1
                elif href.startswith("#"):
                    link_forms["fragment"] += 1
                else:
                    link_forms[f"other:{href[:30]}"] += 1
            if name == "bcl:definition":
                terms = [x for x in e.iter()
                         if local(x.tag) == "in:term"]
                term_in_def[len(terms)] += 1
    out = {
        "documents": len(docs),
        "errors": errors,
        "roots": {f"{k[0]}|{k[1]}": v for k, v in roots.items()},
        "stubsNoContent": stubs,
        "elements": dict(elems.most_common()),
        "attributes": {k: dict(v) for k, v in attrs.items()},
        "linkForms": dict(link_forms.most_common()),
        "termsPerDefinition": {str(k): v for k, v in term_in_def.items()},
        "totalBytes": sum(sizes),
        "largest": sorted(zip(sizes, [os.path.basename(d) for d in docs]),
                          reverse=True)[:10],
    }
    with open(os.path.join(SRC, "census.json"), "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({k: out[k] for k in
                      ("documents", "roots", "linkForms",
                       "termsPerDefinition", "totalBytes")}, indent=1))
    print("stubs:", len(stubs), "errors:", len(errors))
    print("elements:", json.dumps(out["elements"], indent=0)[:3000])


if __name__ == "__main__":
    main()
