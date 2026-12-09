#!/usr/bin/env python3
"""Fetch: BC Laws CiviX API -> local cache under src-data/.

Usage:
  python3 tools/fetch.py crawl    # walk the content tree, write manifest
  python3 tools/fetch.py docs     # fetch every manifest document's XML
  python3 tools/fetch.py all      # crawl + docs

Source: BC Laws, King's Printer for British Columbia,
https://www.bclaws.gov.bc.ca, CiviX Server API:
  content listings: /civix/content/complete/statreg/{id}/
  documents (raw XML): /civix/document/id/complete/statreg/{docId}/xml
Licence: King's Printer Licence - British Columbia
(https://www.bclaws.gov.bc.ca/standards/Licence.html).
Nothing under src-data/ is committed; see REPRODUCE.md.

Crawl rules (declared in MODEL.md as A-rules):
  - the statreg root's letter dirs ("-- A --" .. "-- Z --") hold one
    folder per Act; root-level documents (Tables of Legislative
    Changes, user guide) and the media dir are out of scope.
  - an Act folder's own XML document is the Act. If the folder has a
    subdir titled "Act" holding a document whose id ends "_multi",
    that multi document is the Act (the parts and the .htm table of
    contents are not separate instruments).
  - the subdir titled "Regulations" holds the Act's regulations;
    each XML document in it is one regulation.
  - subdirs for tables of legislative changes, historical tables,
    and point-in-time versions are not fetched.
Fetching is resumable: cached files are never refetched. Listings
and documents are fetched with a small worker pool; the manifest
order is the listing order regardless of fetch order.
"""
import json, os, sys
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

BASE = "https://www.bclaws.gov.bc.ca/civix"
ROOT = os.path.join(os.path.dirname(__file__), "..")
SRC = os.path.join(ROOT, "src-data")
CONTENT = os.path.join(SRC, "content")
DOCS = os.path.join(SRC, "docs")
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 Chrome/120.0 Safari/537.36"}
WORKERS = 8


def get(url, dest=None):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read()
    if dest:
        tmp = dest + ".tmp"
        with open(tmp, "wb") as f:
            f.write(data)
        os.replace(tmp, dest)
    return data


def listing(idx):
    """Content listing for a dir id, cached under src-data/content/."""
    path = os.path.join(CONTENT, idx + ".xml")
    if not (os.path.exists(path) and os.path.getsize(path) > 0):
        get(f"{BASE}/content/complete/statreg/{idx}/", path)
    root = ET.parse(path).getroot()
    out = []
    for e in root:
        out.append({
            "kind": e.tag,
            "title": e.findtext("CIVIX_DOCUMENT_TITLE") or "",
            "id": e.findtext("CIVIX_DOCUMENT_ID") or "",
            "loc": e.findtext("CIVIX_DOCUMENT_LOC") or "",
            "ext": e.findtext("CIVIX_DOCUMENT_EXT") or "",
        })
    return out


SKIP_TITLES = ("Tables of Legislative Changes",
               "Table of Legislative Changes", "Tables of Concordance",
               "Historical Table", "Act Point in Time",
               "Regulations Point in Time", "Regulation Point in Time",
               "Regulations Point In Time", "Amendments",
               "Amendments Not in Force", "Amending Agreements",
               "Reciprocating Jurisdiction Orders")


def skip_title(title):
    return title.strip() in SKIP_TITLES


def reg_base(doc_id):
    """Base id of a regulation document: strips a trailing
    _NN part suffix when the remainder still contains an
    underscore (168_2009_01 -> 168_2009; 261_93_00_multi is
    handled by the _multi rule before this is consulted)."""
    base = doc_id[:-len("_multi")] if doc_id.endswith("_multi") \
        else doc_id
    parts = base.split("_")
    if len(parts) >= 3 and parts[-1].isdigit():
        return "_".join(parts[:-1])
    return base


def crawl():
    notes = []
    manifest = []

    def add(doc_id, kind, how, fold, title, loc):
        manifest.append({"docId": doc_id, "kind": kind,
                         "folderId": fold["id"],
                         "folderTitle": fold["title"],
                         "title": title, "loc": loc, "how": how})

    def resolve_reg_dir(dir_id, fold, depth=0):
        """A regulation held in its own dir: mirrors the Act
        folder rules (a _multi document wins; a single document
        is the regulation; several documents with distinct
        bases are separate regulations; several parts of one
        base with no _multi are an anomaly). Other subdirs are
        descended into, minus the skip titles."""
        entries = listing(dir_id)
        docs = [e for e in entries if e["kind"] == "document"
                and e["ext"] == "xml"]
        dirs = [e for e in entries if e["kind"] == "dir"]
        multis = [e for e in docs if e["id"].endswith("_multi")]
        if multis:
            bases = {reg_base(e["id"]) for e in multis}
            for e in multis:
                add(e["id"], "reg", "regdir-multi", fold,
                    e["title"], e["loc"])
            for e in docs:
                if e not in multis and reg_base(e["id"]) not in bases:
                    add(e["id"], "reg", "regdir-direct", fold,
                        e["title"], e["loc"])
        elif len(docs) == 1:
            add(docs[0]["id"], "reg", "regdir-direct", fold,
                docs[0]["title"], docs[0]["loc"])
        elif len(docs) > 1:
            bases = {reg_base(e["id"]) for e in docs}
            if len(bases) == len(docs):
                for e in docs:
                    add(e["id"], "reg", "regdir-direct", fold,
                        e["title"], e["loc"])
            else:
                notes.append(f"folder {fold['id']} ({fold['title']}): "
                             f"regulation dir {dir_id} holds "
                             f"{len(docs)} parts of {sorted(bases)} "
                             f"with no _multi document; parts NOT "
                             f"fetched")
        if depth < 3:
            for e in dirs:
                if skip_title(e["title"]):
                    continue
                resolve_reg_dir(e["id"], fold, depth + 1)

    letters = [e for e in listing("statreg")
               if e["kind"] == "dir" and e["title"].startswith("-- ")]
    print(f"letter dirs: {len(letters)}", file=sys.stderr)
    letter_folders = {}
    with ThreadPoolExecutor(WORKERS) as ex:
        for letter, folders in zip(letters, ex.map(
                lambda L: listing(L["id"]), letters)):
            letter_folders[letter["id"]] = folders
    folders = []
    for letter in letters:
        for fold in letter_folders[letter["id"]]:
            if fold["kind"] != "dir":
                notes.append(f"letter {letter['title']}: non-dir child "
                             f"{fold['kind']} {fold['id']} {fold['title']}")
            else:
                folders.append(fold)
    print(f"act folders: {len(folders)}", file=sys.stderr)
    with ThreadPoolExecutor(WORKERS) as ex:
        folder_entries = list(ex.map(lambda f: listing(f["id"]), folders))
    subdir_ids = []
    for entries in folder_entries:
        for e in entries:
            if e["kind"] == "dir" and e["title"] in (
                    "Act", "Regulations", "Regulation", "Supplement"):
                subdir_ids.append(e["id"])
    subdir_ids = list(dict.fromkeys(subdir_ids))
    with ThreadPoolExecutor(WORKERS) as ex:
        sub_listings = dict(zip(subdir_ids,
                                ex.map(lambda i: listing(i), subdir_ids)))
    for fold, entries in zip(folders, folder_entries):
        docs = [e for e in entries if e["kind"] == "document"
                and e["ext"] == "xml"]
        subdirs = {e["title"]: e for e in entries if e["kind"] == "dir"}
        main = None
        if "Act" in subdirs:
            act_entries = sub_listings[subdirs["Act"]["id"]]
            multi = [e for e in act_entries
                     if e["kind"] == "document"
                     and e["id"].endswith("_multi")]
            parts = [e for e in act_entries
                     if e["kind"] == "document" and e["ext"] == "xml"
                     and not e["id"].endswith("_multi")]
            if multi:
                main = dict(multi[0], how="multi")
                if docs:
                    notes.append(f"folder {fold['id']} ({fold['title']}): "
                                 f"has both direct docs and an Act/multi "
                                 f"subdir; multi used")
            elif len(parts) == 1:
                main = dict(parts[0], how="single-part")
            elif parts:
                notes.append(f"folder {fold['id']} ({fold['title']}): "
                             f"Act subdir with {len(parts)} parts and "
                             f"no _multi document; parts NOT fetched")
        elif len(docs) == 1:
            main = dict(docs[0], how="direct")
        elif len(docs) > 1:
            notes.append(f"folder {fold['id']} ({fold['title']}): "
                         f"{len(docs)} direct XML documents, no Act "
                         f"subdir; first used, rest recorded")
            main = dict(docs[0], how="direct-multi-doc")
            for extra in docs[1:]:
                notes.append(f"  extra doc: {extra['id']} {extra['title']}")
        if main is None:
            notes.append(f"folder {fold['id']} ({fold['title']}): "
                         f"no main document found")
        else:
            add(main["id"], "act", main["how"], fold,
                main["title"], main["loc"])
        if "Supplement" in subdirs:
            for e in sub_listings[subdirs["Supplement"]["id"]]:
                if e["kind"] == "document" and e["ext"] == "xml":
                    add(e["id"], "act", "supplement", fold,
                        e["title"], e["loc"])
        reg_sub = subdirs.get("Regulations") or subdirs.get("Regulation")
        if reg_sub is not None:
            for reg in sub_listings[reg_sub["id"]]:
                if reg["kind"] == "document" and reg["ext"] == "xml":
                    add(reg["id"], "reg", "reg-subdir", fold,
                        reg["title"], reg["loc"])
                elif reg["kind"] == "dir":
                    resolve_reg_dir(reg["id"], fold)
                else:
                    notes.append(f"folder {fold['id']}: Regulations "
                                 f"child skipped: {reg['kind']} "
                                 f"{reg['id']} {reg['title']}")
        other = [t for t in subdirs
                 if t not in ("Act", "Regulations", "Regulation",
                              "Supplement")
                 and not skip_title(t)]
        for t in other:
            notes.append(f"folder {fold['id']} ({fold['title']}): "
                         f"unrecognised subdir {t!r} not crawled")
    kept = []
    for d in manifest:
        if "anif" in d["docId"]:
            notes.append(f"amendments-not-in-force version dropped "
                         f"(the in-force document is the instrument): "
                         f"{d['docId']}")
            continue
        kept.append(d)
    manifest = kept
    multi_bases = {reg_base(d["docId"]) for d in manifest
                   if d["docId"].endswith("_multi")}
    kept = []
    for d in manifest:
        did = d["docId"]
        if not did.endswith("_multi") and any(
                did.startswith(b + "_") for b in multi_bases):
            notes.append(f"part document dropped (its _multi document "
                         f"is the instrument): {did}")
            continue
        kept.append(d)
    manifest = kept
    with open(os.path.join(SRC, "manifest.json"), "w") as f:
        json.dump({"documents": manifest, "notes": notes}, f, indent=1)
    print(f"manifest: {len(manifest)} documents, {len(notes)} notes",
          file=sys.stderr)


def fetch_doc(doc):
    dest = os.path.join(DOCS, doc["docId"] + ".xml")
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        return None
    err = None
    for _ in range(3):
        try:
            get(f"{BASE}/document/id/complete/statreg/{doc['docId']}/xml",
                dest)
            return None
        except Exception as e:  # noqa: BLE001 - recorded, run continues
            err = e
            if os.path.exists(dest):
                os.remove(dest)
    return {"docId": doc["docId"], "error": str(err)}


def docs():
    man = json.load(open(os.path.join(SRC, "manifest.json")))
    todo = man["documents"]
    with ThreadPoolExecutor(WORKERS) as ex:
        errors = [e for e in ex.map(fetch_doc, todo) if e]
    with open(os.path.join(SRC, "fetch-errors.json"), "w") as f:
        json.dump(errors, f, indent=1)
    print(f"docs done: {len(todo)} in manifest, {len(errors)} errors",
          file=sys.stderr)


if __name__ == "__main__":
    os.makedirs(CONTENT, exist_ok=True)
    os.makedirs(DOCS, exist_ok=True)
    cmd = sys.argv[1] if len(sys.argv) > 1 else "all"
    if cmd in ("crawl", "all"):
        crawl()
    if cmd in ("docs", "all"):
        docs()
