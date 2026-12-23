#!/usr/bin/env python3
"""Render a BC Text candidate from the pinned official XML snapshot."""
import argparse
import json
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
BLOCKS = {r["block"]: r for r in json.loads(
    (ROOT / "evidence/bc-sources/manifest.json").read_text())}


def tag(node):
    return node.tag.rsplit("}", 1)[-1]


def plain(node):
    return " ".join("".join(node.itertext()).split())


def child(node, name):
    return next((plain(x) for x in node if tag(x) == name), "")


def content(node, depth=0):
    result = []
    name = tag(node)
    if name == "trow":
        cells = [" ".join(" ".join(x.itertext()).split()).replace("|", "\\|")
                 for x in node if tag(x) == "entry"]
        result.append("| " + " | ".join(cells) + " |")
        if cells and cells[0].startswith("Column 1"):
            result.append("| " + " | ".join("---" for _ in cells) + " |")
        return result
    if name in ("text", "lefttext", "centertext"):
        value = plain(node)
        if value:
            result.append("  " * depth + value)
        return result
    if name in ("marginalnote", "num", "provisionsnote"):
        return []
    label = child(node, "num")
    if label and name in ("subsection", "paragraph", "subparagraph", "clause", "subclause"):
        result.append("  " * depth + f"({label})")
    for item in node:
        result.extend(content(item, depth + (1 if label and name != "section" else 0)))
    return result


def render(block, claim):
    row = BLOCKS[block]
    root = ET.parse(ROOT / row["file"]).getroot()
    lines = [f'# {row["title"]}', "",
             f'Claim: [#{claim}](https://github.com/richardsondx/lean-canadian-law/issues/{claim})',
             "", f'Source: [BC Laws CiviX XML]({row["source"]}).',
             "English consolidation retrieved December 23, 2026.",
             f'Source SHA-256: `{row["sha256"]}`.', "",
             "## Scoped text", ""]
    if claim is None:
        lines = [line for line in lines if not line.startswith("Claim: ")]
        lines = [line for i, line in enumerate(lines) if not (not line and i and not lines[i-1])]
    sections = [x for x in root.iter() if tag(x) == "section"]
    if block == "bc-96103":
        sections = [x for x in sections if child(x, "num") == "1"]
    for section in sections:
        lines += [f'### {child(section, "num")} · {child(section, "marginalnote")}', ""]
        lines += content(section)
        lines += [""]
    if block != "bc-96103":
        for schedule in (x for x in root.iter() if tag(x) == "schedule"):
            lines += ["### Schedule", ""]
            lines += content(schedule)
            lines += [""]
    lines += ["## Scope notes", ""]
    if block == "bc-96103":
        lines += ["Body section 1 only. The structural fixture at `golden/96103.json` records the five tagged definitions. Municipal adoption is outside this block."]
    elif block == "bc-25024":
        lines += ["The consolidation marks sections 1–46 and 47–51 not in force. Section 59 sets commencement by regulation. A later commencement requires a new source review."]
    elif block == "bc-96311":
        lines += ["The combined ranges other than section 34 are marked repealed. Section 34 contains the remaining substantive provisions."]
    else:
        lines += ["The block covers the sections and any schedule shown above. References to other enactments retain their source meaning and require separate interpretation for Rules."]
    lines += ["", "Source: King's Printer for British Columbia, used under the King's Printer Licence – British Columbia.", ""]
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("block", choices=sorted(BLOCKS))
    parser.add_argument("claim", type=int)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.claim < 1:
        parser.error("A positive central claim number is required")
    args.output.write_text(render(args.block, args.claim))
