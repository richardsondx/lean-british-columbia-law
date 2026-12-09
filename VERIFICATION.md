# VERIFICATION.md: independent verification of the British Columbia build

Verifier run, Dec 9, 2026. The verifier did not write the
generator. Everything below was recomputed from the raw
source with the verifier's own code.

## Method in brief

- A fresh parser was written for this run (Python, standard
  library only, in `/tmp`, not in the repo). It does not
  import or copy `tools/generate.py`, and neither
  `tools/generate.py` nor `tools/check-golden.py` was run.
- The parser reads the raw CiviX XML of all 3,463 documents
  in `src-data/manifest.json` and applies the rules as
  written in MODEL.md: section identity (context, label)
  with the Nth `bcl:schedule` element giving context `schN`;
  `bcl:section` and `bcl:rule` as section-level units (B2,
  B8); subdivisions by the B4 kinds plus `sr:` for subrules;
  a definition is the first `in:term` of each
  `bcl:definition` (B5); external references are `bcl:link`
  elements canonicalized under A5 including the stem forms;
  definition references are `in:term` outside definitions
  (R2); references inside `oasis:table` are the table class
  (B6); `in:desc`, `bcl:marginalnote`, and provisions notes
  are excluded (B7); a document with no content element is
  a stub (A4).
- Internal references are the one layer this parser does
  not re-extract: they are untagged text citations, the
  generator's documented extraction layer. Per the task,
  the generator's recorded references were taken from
  `src-data/cache.json` and each one's resolution and
  carried position were checked against the verifier's own
  section identities. The same applies to the internal
  class inside tables.
- Fault lists were recomputed from the verifier's own
  parsed records and compared against the published CSVs
  as multisets (row order ignored, multiplicity counted).

## 1. Recounts: claimed vs recomputed

Claimed is `results/counts.json`; the README states the
same numbers in prose (checked line by line, all agree).

| Item | Claimed | Mine | Verdict |
| --- | --- | --- | --- |
| Instruments, total | 3,463 | 3,463 | MATCH |
| Acts | 890 | 890 | MATCH |
| Regulations | 2,573 | 2,573 | MATCH |
| Sections (incl. rules) | 56,078 | 56,078 | MATCH |
| Subdivisions | 368,253 | 368,253 | MATCH |
| External references (tagged) | 23,890 | 23,890 | MATCH |
| Definition references (tagged) | 4,139 | 4,139 | MATCH |
| Table refs, external (tagged) | 1,542 | 1,542 | MATCH |
| Table refs, definition (tagged) | 37 | 37 | MATCH |
| Table refs, internal (recorded layer) | 5,361 | 5,361 in cache | MATCH |
| Table refs, total | 6,940 | 6,940 | MATCH |
| Internal references (recorded layer) | 59,525 | 59,525 in cache | MATCH |
| Stubs | 1,332 | 1,332 | MATCH |
| Anomalies | 597 | 597 | MATCH |
| Shards | 37 | 37 files in `Gen/` | MATCH |

Notes on the recount:

- Definitions: the corpus holds 23,669 defined terms by
  the B5 rule. `counts.json` publishes no separate
  definitions total, so there is no claimed number to
  match; the `def:` entries are inside the subdivisions
  total, which matches.
- README arithmetic checks: 59,525 + 23,890 + 4,139 =
  87,554 cross-references, as printed; 5,361 + 1,542 + 37
  = 6,940 table references, as printed; external faults
  2,254 + 4 + 0 = 2,258, as printed.
- Per-record agreement with the generator's cache is
  total, not just in aggregate: for all 3,463 documents,
  the verifier's section identities, subdivision lists,
  definition lists, external references, definition
  references, table-class tagged references, and stub
  flags are identical to `src-data/cache.json`, document
  by document, in order. Zero documents differ in any
  category.
- The verifier's instrument index (canonical keys, crawl
  order) equals the cache index exactly, all 3,463 keys,
  no duplicates.

## 2. Fault-list reproduction

Each list was recomputed independently and compared with
the published CSV as a multiset.

- Internal faults: the cache's 59,525 recorded references
  were resolved against the verifier's own section
  identities, using the Lean rule (the carried position
  must hold exactly the (context, label) pair the
  reference names, schedule targets included). Result:
  3,060 faults. Exact agreement with
  `results/faults-internal.csv` (3,060 rows) and with the
  cache's own fault lists. Position correctness: every
  one of the 59,525 recorded positions equals the first
  index of its target pair in the verifier's section list,
  or the list length when the target is absent. Zero
  position errors.
- External faults: from the verifier's own tagged
  references and own index. Result: 2,258 faults. Exact
  agreement with `results/faults-external.csv` (2,258
  rows). Breakdown recomputed: 2,254 `http` targets, 0
  tables-of-legislative-changes targets, 4 named targets
  not in the index, matching `counts.json`. Position
  check on the cache's external triples: all 23,890
  recorded positions are correct against the verifier's
  index. Zero errors.
- Definition-reference faults: from the verifier's own
  tagged uses, local scope (term must be in the same
  instrument's own definition list). Result: 3,714
  faults. Exact agreement with `results/faults-defRefs.csv`
  (3,714 rows). Position check on the cache's defRef
  triples: all 4,139 positions correct. Zero errors.
- Duplicates: from the verifier's own section identities,
  one row per (context, label) with a non-empty label
  occurring at least twice in one instrument. Result: 64.
  Exact agreement with `results/duplicates.csv` (64 rows).
- Table references: the verifier's tagged table rows plus
  the cache's recorded internal table rows reproduce
  `results/table-refs.csv` exactly as a multiset (6,940
  rows: 5,361 internal, 1,542 external, 37 definition).

No itemized differences exist in any list: every
comparison above is exact, with no rows only on one side.

## 3. Golden corpus

`results/golden-check.txt` reports 4 of 4 pass. The
verifier checked the four hand-written cases
(`golden/196_2023.json`, `292_96.json`, `96103.json`,
`96113.json`) against its own parse of the same four raw
documents (docIds `196_2023`, `292_96`, `96103_01`,
`96113_01`):

- Sections: the full ordered (ctx, label, subdivisions)
  lists are identical to the golden files in all 4 cases.
  Section counts: 7, 18, 19, 157, all as written.
  Subdivision counts: 79, 162, 94, 1,238, all as written.
- Definitions: identical lists in all 4 cases.
- Tagged external references and definition references:
  identical ordered (site, target) lists in all 4 cases.
- Internal references: the golden lists equal the cache's
  recorded lists for these four documents, and the fault
  lists the verifier computes from its own identities
  (internal, external, defRefs) equal the golden fault
  lists in all 4 cases, including the one definition fault
  in 96103 (`body:6.5`, "appeal board") and the 13 `http`
  external faults in 96113.
- Table class: golden table lists are empty except
  96113's five internal table references at `body:3`,
  which equal the cache's recorded table list for that
  document exactly.

Verdict: the four cases' hand-written values are
consistent with the verifier's own parse in every field
checked.

## 4. Precision record

`results/precision.json` against
`src-data/precision-verdicts.json`, arithmetic only (the
sample was not re-judged):

- The verdicts file holds exactly 120 items, matching the
  stated sample size of 120.
- Verdict counts in the file: 115 correct, 5 wrong,
  matching `precision.json` (correct 115, wrong 5).
- The five wrong items are the same five in both files:
  items 32, 72, 94, 101, 116.
- 115 / 120 = 0.95833..., recorded as 0.9583 and stated as
  95.8 percent in the README and MODEL.md. Correct.
- Population: `precision.json` states 59,525, which equals
  the internal-reference total in `counts.json` and the
  cache total the verifier counted. Seed 20261209 matches
  MODEL.md and the README.

## 5. Lean build spot-checks

- `lake env lean Gen/acts-01.lean`: exit 0, no output.
  (The first attempt was cut off by a runtime restart
  before producing a result; the check was re-run from
  scratch and completed with exit 0.)
- `lake env lean Gen/regs-17.lean`: exit 0, no output.
  This shard holds `instr_3449`, the largest instrument
  (chapter `296_97`, 2,118 sections, 1,131 internal
  references), whose internal check is stated in chunked
  form (`instr_3449_internal_0` and following, over
  `internalFaultsFor`), as MODEL.md and `BcLaw/Basic.lean`
  describe.
- `results/build-log.txt`: exactly 37 lines beginning
  `PASS`, zero lines containing `FAIL`, ending with
  `BUILD-ALL DONE`. The 37 names match the 37 files in
  `Gen/` (acts-01 to acts-20, regs-01 to regs-17).
- No `sorry` and no `native_decide` anywhere in `BcLaw/`
  or `Gen/` (full-text search, zero hits).
- `BcLaw/Index.lean`: the chapter list equals the
  verifier's own instrument key list as a set, and in
  fact also in order: 3,463 entries, identical sequence.

## 6. Model audit dispositions

`MODEL-AUDIT.md` carries findings MA-1 to MA-10.
`MODEL-AUDIT-DISPOSITIONS.md` gives every one a
disposition: MA-1, MA-2, and MA-5 as generator fixes;
MA-3, MA-4, MA-6, MA-7, MA-8, MA-9, and MA-10 as MODEL.md
amendments or stated limits. No finding is left without a
disposition. The three generator fixes were spot-verified
against the data:

- (a) Court rules (MA-1 fix): raw XML census finds 335
  `bcl:rule` elements in the corpus, and the section
  recount includes them. Document `187_2024` has 11
  `bcl:rule` and 104 `bcl:subrule` elements and no
  `bcl:section`; the verifier's parse records 11 sections
  and 104 `sr:` subdivisions for it. Document `311_76`:
  9 rules, 31 subrules raw; 9 sections, 31 `sr:`
  subdivisions recorded. Document `168_2009_00_multi`:
  134 rules plus 20 sections raw; 154 sections recorded,
  1,336 `sr:` subdivisions. One precision note: only 8
  documents contain a `bcl:rule` element; the ninth
  court-rules instrument named in the audit, `100_2005`,
  contains 18 `bcl:subrule` and no `bcl:rule` elements,
  exactly as the audit's own table records. The nine
  instruments' rules total 335, matching the README's
  "335 rules in the nine court-rules regulations".
- (b) Empty-label anomalies (MA-2 fix):
  `results/anomalies.json` holds 597 generator anomalies,
  matching `counts.json`. Of these, exactly 93 are
  section-or-rule entries with an empty `bcl:num` (the
  verifier's own parse independently produces 93 such
  anomalies, and 597 anomalies in total). 597 is 93 more
  than the pre-fix 504 the audit reported. Confirmed.
- (c) Named external faults (MA-5 fix):
  `results/faults-external.csv` contains exactly 4 rows
  whose target is neither an `http` address nor a
  tables-of-legislative-changes document, and all 4 name
  the target `12037_00`: `96141` at `body:197`, `328_90`
  at `body:2`, and `99_2017` at `body:4` twice. The
  verifier's independent reproduction gives the same 4
  rows. Confirmed.

## 7. Discrepancies found

None in any count, fault list, or published claim checked.
Every recomputed number equals the published number
exactly, and every compared list agrees in full. The only
items worth recording are coverage notes, not errors:

- `counts.json` publishes no corpus-wide definitions
  total, so the verifier's definitions recount (23,669)
  has no claimed counterpart; the definition entries are
  covered indirectly through the subdivisions total,
  which matches.
- The extracted layers (59,525 internal references and
  5,361 internal table references) were verified for
  resolution and position correctness against the
  verifier's own structure, and through the golden corpus,
  but were not independently re-extracted from the text;
  that is the boundary the task set, and it is the same
  boundary the repo itself declares for the measured
  layer (95.8 percent precision, recall not measured).

## Judge record

Judge run, Dec 9, 2026, fresh context. Per-unit verdicts
on the CHARTER completion predicate:

- Unit 1 (coverage): PASS. The verifier's fresh parser
  recounts all 3,463 instruments with per-document
  agreement in every category; exclusions are named with
  source-side reasons (MODEL.md A1 to A2, E1 to E7).
- Unit 2 (kernel-proved checks, layers never blurred):
  PASS. The tagged layer and the extracted layer are
  labelled everywhere their numbers appear; the defRef
  count carries its local-scope caution; duplicates are
  labelled an executable check. The judge verified the
  chunked theorem in `Gen/regs-17.lean` directly:
  `instr_3449_internal` states the whole-list fact and is
  assembled from the five chunk theorems over
  `internalFaultsFor` with the append lemma; it does not
  substitute a chunk statement for the whole-list fact.
- Unit 3 (results/ contents): PASS. Row counts checked
  against the published counts and the verifier's
  reproductions.
- Unit 4 (build): PASS. 37 PASS lines matching the 37
  shards, spot-checks at exit 0, no `sorry`, no
  `native_decide`, no extra axioms.
- Unit 5 (branding): PASS. Flag sourced from Wikimedia
  Commons with its public-domain status stated.
- Unit 6 (README accuracy): FAIL at first ruling. The
  README stated 36 shards (the real number is 37) and its
  method summary cited the MODEL.md rules as "B1 to B7,
  T1 to T3", omitting B8 and the full T range. Both were
  corrected the same day (37 files; "A1 to A5, B1 to B8,
  T1 to T6"), and a fresh re-judge ruled PASS, confirming
  every other published number against counts.json and
  precision.json in the same pass.
- Unit 7 (push): NOT YET ASSESSABLE at first ruling,
  push pending as the coordinator's next step. Closed by
  the coordinator after the re-judge: see the unit record
  in CHARTER.md for the remote HEAD verification.
- Unit 8 (hard gate): FAIL at first ruling. Two open
  items were not named in the README limits: the MA-3
  intra-schedule numbering-restart limit (it appeared
  only in the Results duplicates paragraph), and the
  precision residual classes carried unfixed in MODEL.md.
  Both were added to the README Limits section the same
  day, and the re-judge ruled PASS: the hard gate holds.
- Unit 9 (four federal lessons): PASS. Block attribution
  (T1 to T6), combined labels recorded verbatim as a
  declared BC difference (I2), table references classed
  separately from the start (B6), and (context, label)
  section identity (I1), each ruled on in MODEL.md and
  addressed by the model audit.

Overall ruling after the re-judge: COMPLETE except for
unit 7, which the coordinator closes by pushing and
verifying remote HEAD equals local HEAD.
