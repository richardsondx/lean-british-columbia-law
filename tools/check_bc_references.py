#!/usr/bin/env python3
"""Check reproducible BC source references against pinned official XML."""
import hashlib
from pathlib import Path
import xml.etree.ElementTree as ET
from render_bc_text import ROOT, BLOCKS, render, tag, plain


def main():
    for key, row in BLOCKS.items():
        source = (ROOT / row["file"]).read_bytes()
        if hashlib.sha256(source).hexdigest() != row["sha256"]:
            raise ValueError(f"{key}: source hash")
        root = ET.fromstring(source)
        reference = (ROOT / "evidence/bc-references" / (key + ".md")).read_text()
        if reference != render(key, None):
            raise ValueError(f"{key}: reference differs from source build")
        normalized = " ".join(reference.split())
        sections = [node for node in root.iter() if tag(node) == "section"]
        if key == "bc-96103":
            sections = sections[:1]
        for section in sections:
            for node in section.iter():
                if tag(node) in ("text", "lefttext", "centertext"):
                    fragment = plain(node)
                    if fragment and fragment not in normalized:
                        raise ValueError(f"{key}: source text missing: {fragment[:80]}")
        print(key, "OK")
    

if __name__ == "__main__":
    main()
