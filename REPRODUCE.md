# Reproduce this repo from the official source

Everything generated in this repo comes from one official
source. No law text or structure was typed by hand, except
the conversion code itself and the golden corpus in
`golden/` (hand-written expectations used to test the
generator, not part of the generated data).

## Source

BC Laws, https://www.bclaws.gov.bc.ca, published by the
King's Printer for British Columbia, through the public
CiviX API (https://www.bclaws.gov.bc.ca/bclawsapi.html).
No key is required.

- Content listings are served at
  `https://www.bclaws.gov.bc.ca/civix/content/complete/statreg/{id}/`
  and return XML naming every child folder and document.
  The statreg tree is: a root, one folder per initial
  letter, one folder per Act, and inside an Act folder the
  main document plus subfolders (Regulations, Supplement,
  and the out-of-scope folders listed in MODEL.md rule A1).
- A document is served as XML at
  `https://www.bclaws.gov.bc.ca/civix/document/id/complete/statreg/{docId}/xml`.
  The document id is used verbatim (for example `96103_01`,
  `21025`, `92_2024`).
- Scope, exclusions, and the crawl rules (including how
  multi-part Acts, supplements, and regulation
  sub-collections resolve to instruments) are MODEL.md
  rules A1 to A5.

This repo was built from the fetch taken on December 9,
2026. The fetcher is resumable: it caches every listing and
document under `src-data/` and skips what it already has.

The legislative materials are used in accordance with the
King's Printer Licence – British Columbia
(https://www.bclaws.gov.bc.ca/standards/Licence.html): a
worldwide, royalty-free, perpetual, non-exclusive licence
for any lawful purpose, with conditions including due
diligence for accuracy and currency and the prescribed
attribution statement, which is reproduced in
[LICENSE](LICENSE). The online consolidation is not an
official version. This repo holds structural data extracted
from the XML, not a reproduction of the official text.

## Steps

```sh
# 1. Crawl the statreg tree and fetch every in-scope
#    document into src-data/ (not committed)
python3 tools/fetch.py

# 2. Parse the documents and generate Lean and results
python3 tools/generate.py

# 3. Check the generator against the hand-written golden corpus
python3 tools/check-golden.py

# 4. Build and check everything (library, then every shard)
sh tools/build-all.sh
```

`src-data/` is not committed. The generated files it
produces are: `BcLaw/Index.lean`, `Gen/*.lean`, and
everything under `results/`.

The modelling assumptions the generator follows are written
down in [MODEL.md](MODEL.md).

## Toolchain

Lean 4.23.0, Lake 5.0.0, core Lean only. No Mathlib.
Python 3 standard library only, for the fetcher, the
generator, and the precision sampler.
