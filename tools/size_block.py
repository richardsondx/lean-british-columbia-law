"""Federal sizing decision for a proposed scope. Never grants a claim."""

import json, argparse
from pathlib import Path


def decision(sections, rules, definitions):
    metrics = {
        "sections": (sections, 12),
        "rules": (rules, 60),
        "definitions": (definitions, 40),
    }
    if any(
        v is not None and (type(v) is not int or v < 0) for v, _ in metrics.values()
    ):
        raise ValueError("Invalid estimate")
    if not sections:
        return "missing section evidence"
    triggers = [
        key for key, (v, limit) in metrics.items() if v is not None and v > limit
    ]
    if triggers:
        return "steward split decision required for " + ", ".join(triggers)
    if None in [rules, definitions]:
        return "estimates pending"
    return "below split triggers"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("id", nargs="?")
    parser.add_argument("--rules", type=int)
    parser.add_argument("--definitions", type=int)
    a = parser.parse_args()
    rows = json.loads(
        (Path(__file__).resolve().parents[1] / "docs/scope-review.json").read_text()
    )
    seen = set()
    for row in rows:
        if row["id"] in seen:
            raise ValueError("Duplicate block ID")
        seen.add(row["id"])
        if a.id and a.id != row["id"]:
            continue
        print(
            row["id"],
            decision(max(map(len, row["sections"].values())), a.rules, a.definitions),
        )
    if a.id and a.id not in seen:
        parser.error("Unknown scope")
