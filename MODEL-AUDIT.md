# MODEL-AUDIT.md: model audit of the British Columbia generator

Independent audit, Dec 9, 2026. Method: anomaly sampling over
the raw CiviX XML of all 3,463 documents listed in
`src-data/manifest.json` (full-corpus censuses of element and
attribute names, section ancestors, root statuses, labels, and
href forms, plus targeted reads of the strangest clusters),
checked against `tools/generate.py`, `results/`, and the
generator's own record cache (`src-data/cache.json`). The
auditor is not the generator's author.

Headline: the block families MODEL.md names are handled as
written, with two exceptions (MA-2, MA-4). The serious
problems are families MODEL.md never names at all: the
court-rules block family (MA-1), repeated numbering inside a
single schedule element (MA-3), and in-content editorial
elements whose exclusion works by accident of structure
rather than by the rule MODEL.md states (MA-9).

## Findings

### MA-1. `bcl:rule` / `bcl:subrule` are a whole unmodeled block family: 9 court-rules regulations have no sections in the data

- Class: elements not mentioned in MODEL.md. The corpus has
  335 `bcl:rule` and 3,387 `bcl:subrule` elements, all in 9
  regulations, where the numbered unit of the instrument is
  a rule (`<bcl:rule><bcl:num>1-1</bcl:num>...`), not a
  `bcl:section`. MODEL.md's block rules (B1 to B7) never
  mention either element, and `subrule` is not in the
  generator's subdivision table either.
- Evidence (document, rules / subrules / `bcl:section`s, and
  what the generator recorded):
  - `311_76` Patients Property Act Rules: 9 / 31 / 0.
    Recorded: 0 sections, 5 internal references, all 5 are
    faults.
  - `10_311_76a`, same title and shape: 9 / 31 / 0.
    Recorded identically (0 sections, 5 internal faults).
    This also looks like a second copy of the same rules
    crawled as a separate instrument; flagged for the crawl
    record, not resolved here.
  - `30_2001` Provincial Court (Adult Guardianship) Rules:
    9 / 90 / 0. Recorded: 0 sections, 2 internal references,
    both faults.
  - `100_2005` Compensation Action Procedure Rule: 0 / 18 /
    0. Recorded: 0 sections, 0 internal references.
  - `187_2024` Provincial Court rules: 11 / 104 / 0.
    Recorded: 0 sections, 24 internal references, all 24
    faults.
  - `533_95` Provincial Court (Child, Family and Community
    Service Act) Rules: 10 / 117 / 4. Recorded: only the 4
    incidental `bcl:section` elements (all with empty
    labels, see MA-2).
  - `261_93_00_multi` Small Claims Rules: 35 / 525 / 2.
  - `168_2009_00_multi` Supreme Court Civil Rules: 134 /
    1,336 / 20. Recorded: 20 sections (appendix material),
    6 internal references against 107 external ones.
  - `169_2009_00_multi` Supreme Court Family Rules: 118 /
    1,135 / 15.
- What the generator does: rules are walked as anonymous
  containers. Their `bcl:text` is buffered and scanned, so
  citations inside rules are extracted but sited
  `frontmatter` (or at the nearest incidental section), and
  every one faults because the instrument's section list is
  empty or near-empty. Citations of the form "rule 5.03"
  are never extracted at all (the extractor matches only
  "section N"). Subrules form no subdivision entries.
- Impact: counts and fault lists. The section count
  (55,743) omits up to 335 rule units and their subrules;
  at least 36 internal faults (24 + 5 + 5 + 2 in the four
  zero-section documents) are artifacts of the missing
  units, not broken citations; the internal-reference count
  for these 9 instruments measures only their incidental
  sections.
- Disposition: amend MODEL.md to name the family, then
  either fix the generator (treat `bcl:rule` as a
  section-level unit and `bcl:subrule` as a subdivision) or
  carry the 9 named instruments as a stated limit in the
  README. Silence is the defect: as written, MODEL.md
  claims a block census it does not have.

### MA-2. Sections with an empty `bcl:num` escape the anomaly list B2 promises

- Class: B2 says a section with no `bcl:num` "is recorded
  with the empty label and counted in the generator's
  anomaly list." The generator records an anomaly only when
  the `bcl:num` element is absent (`direct_num` returns
  None). The source's unnumbered sections instead carry a
  self-closing `<bcl:num />`: the element is present, its
  text is empty, the label becomes "" and no anomaly fires.
  `results/anomalies.json` contains zero "section with no
  bcl:num" entries.
- Evidence: 93 empty-label sections in 9 documents:
  `1_2000` 55 of 157 (unnumbered disclosure-form items,
  e.g. a section whose text begins "Provide, either on a
  new page or immediately after the table of contents, the
  following statements..."), `02029_01` 26 (articles of a
  reprinted Hague Convention inside a schedule: `<bcl:num />`
  with text "The States signatory to the present
  Convention,"), `533_95` 4 of 4, `261_93_00_multi` 2 of 2,
  `43_2000` 2 (placeholder sections whose marginal note is
  "[No Sections]"), and 1 each in `96165_00_multi`,
  `r15001_00_multi`, `168_2009_00_multi`, `126_2025`.
- Impact: presentation and auditability, small count
  effect. The 93 are inside the 55,743 section count; no
  citation can ever resolve to them; the duplicate check
  skips empty labels, so collisions among them are
  invisible; and the anomaly list understates exactly the
  class B2 says it captures.
- Disposition: fix generator (record the anomaly when the
  normalized label is empty, not only when the element is
  missing). One-line change; counts do not move.

### MA-3. Numbering restarts inside a single `bcl:schedule` element, so (context, label) identity collides within one schedule

- Class: schedules that reprint several sub-instruments or
  appendices under one `bcl:schedule` element. Rule I1
  gives every section in the Nth schedule element context
  `schN`; rule T2 assumes a schedule's internal references
  can be checked "within the schedule context only." Where
  one schedule element holds several reprinted texts, each
  restarting at 1, the identity pair cannot tell them
  apart.
- Evidence: `02029_01` schedule 1 contains three runs of
  sections labeled `1.`, `2.`, `3.` (plus the unnumbered
  convention articles of MA-2) inside one schedule element.
  `190_84_00_multi` alone accounts for 40 of the 64 rows in
  `results/duplicates.csv` (sch1 1 to 4, sch2 1 to 5, sch3,
  sch4, ...). Same shape in `168_2009` sch4, `169_2009`
  sch3, `387_99` sch1, `490_88` sch1 (labels 1 to 3 or 4
  each, duplicated). In `168_2009_00_multi`, one content
  element holds a single schedule element whose sections
  run 1, 2, 3, 1, 2, 3, 4, 1: several appendices under one
  schedule element. (Two body-context duplicates,
  `24001` body:4 and `60261` body:71A, are also recorded in
  duplicates.csv; their cause was not sampled.)
- What the generator does: duplicates are reported honestly
  in duplicates.csv, but reference resolution takes the
  first occurrence of a (context, label) pair, so a
  citation to the second run's section 2 is checked, and
  positioned, against the first run's section 2.
- Impact: fault verdicts are unaffected (the check is
  existence), but positions (rule R6) inside these
  schedules are conflated, and the duplicate count is a
  symptom of an identity limit MODEL.md does not state.
- Disposition: amend MODEL.md (T2 / I1) to state the limit
  plainly: identity is per schedule element, and repeated
  numbering inside one schedule element is not
  distinguished. There is no XML marker to split the runs
  on, so a generator fix would be invention. Carry in the
  README limits.

### MA-4. Rule A4 defines stubs more narrowly than the generator (and the corpus) behave

- Class: metadata/status inconsistency between MODEL.md
  and the data. A4 defines a stub as a document whose root
  carries `status="Repealed"` and which has no content
  element. The generator treats every document with no
  content element as a stub, whatever its status.
- Evidence: the 1,332 no-content documents by root status:
  Repealed 1,095 (834 regulations, 261 acts), "See
  Regulations Point in Time" 177 regulations, "Title
  Change" 42 acts, "Replaced" 8 acts, "Expired" 2 acts,
  and 8 acts with no status attribute at all. So 237 of
  the 1,332 counted stubs fall outside A4's definition as
  written. The converse direction is clean: no document
  with status Repealed has a content element, and the 6
  acts with status "Not in Force" all have content and are
  read in full, as A4 / T3 intend.
- Impact: none on counts (the generator's behavior matches
  the published stub count of 1,332), but MODEL.md as
  written does not describe the corpus: a reader applying
  A4 literally would treat 237 instruments as unexplained.
- Disposition: amend MODEL.md A4 to define the stub by the
  absence of a content element, with the status census
  above recorded. No generator change.

### MA-5. Six of the ten "named not in index" external faults are alias gaps for nonstandard document ids, not broken links

- Class: canonicalization (rule A5) against document ids
  that do not fit the YYCCC_PP shape A5 assumes.
- Evidence, from `results/faults-external.csv` (all 10
  non-URL external faults):
  - Target `96128_01`, cited by `sup00600` at body:5 (1
    fault). The corpus's 96128 document is `96128rep_01`;
    its canonical key is `96128rep`, because the alias
    builder strips only a trailing 2-digit component and
    the `rep` suffix stays in the key. No alias form
    matches the link's `96128_01` or `96128`.
  - Target `14034_01`, cited by `15029` at body:1 (5
    faults). The corpus document is `14034a`; its key is
    `14034a` and it generates no numeric alias forms, so
    `14034_01` / `14034` never resolve.
  - Target `12037_00` (4 faults: `96141` body:197,
    `328_90` body:2, `99_2017` body:4 twice). No document
    with that stem exists in the manifest at all: this one
    is a genuinely absent target, correctly faulted.
- Impact: fault lists only. `faults-external.csv`
  overstates broken BC links by 6 of its 10 named faults;
  the Lean theorems prove the recorded data, so the proofs
  stand, but the recorded targets are mis-canonicalized.
- Disposition: fix generator (build alias forms that strip
  `rep` / `tc` suffixes and trailing letter suffixes from
  document ids), or amend A5 to name these id shapes as a
  stated limit. Recommend the generator fix, with a golden
  case for a `rep`-suffixed target.

### MA-6. Citations in `bcl:lefttext` / `bcl:centertext` outside forms are never extracted; B3's wording overpromises

- Class: text containers the extractor does not read. Only
  `bcl:text` (and `oasis:line` for the table class) is
  scanned for citations. Rule T5 declares this gap for
  forms; but `lefttext` and `centertext` also carry
  schedule front matter generally, and B3 says unnumbered
  schedule text's references "are sited
  `schN:frontmatter`," which is true only of its tagged
  references.
- Evidence: 23,247 `lefttext` and 8,323 `centertext`
  elements inside content; 1,018 lefttext and 527
  centertext elements contain a "section N" pattern.
  Outside any form: `63_2013`, schedule lefttext, "The
  following persons are prescribed under section 3 of this
  regulation:" (a true internal citation of the host
  regulation, missed). `421_83`, schedule lefttext, "Under
  section 3 of the Anatomy Act, notice is given..." (a
  named citation, R4 class in any case). `391_2000b`
  lefttext source notes in reprinted rules: "[CAA, 1999,
  section 34]". Tagged references in lefttext are recorded
  (30 `bcl:link` and 8 `in:term` elements have a lefttext
  parent); only the pattern-extracted layer misses these
  blocks.
- Impact: counts only, bounded. `internalRefs` (59,536) is
  understated by the internal subset of roughly 1,545
  citation-bearing elements (many are named, parent-Act, or
  form cases that would classify as non-internal anyway).
  No false references are created; precision is unaffected.
- Disposition: amend MODEL.md (B3 and T5) to extend the
  declared lefttext/centertext gap beyond forms, and state
  it in the README limits. A generator fix (scan these
  elements as frontmatter text) is possible but changes
  the measured-precision layer and would need a new sample.

### MA-7. Subdivision entries are recorded for list items inside definitions

- Class: block attribution inside `bcl:definition`. There
  are 16,834 `bcl:paragraph` elements whose direct parent
  is a `bcl:definition`: the (a), (b) items of a
  definition's own text (visible in `1_2000` s. 1.1, where
  a definition's text ends "...are both of the following:"
  and its items are `bcl:paragraph` children of the
  definition). The generator's subdivision branch does not
  check the in-definition flag, so these enter the host
  section's subdivision list as `p:(a)` etc. B4 does not
  distinguish them.
- Impact: presentation and one count. The subdivisions
  total (359,305) includes definition-internal list items
  (at most ~16.8k, those carrying a `bcl:num`). Sections,
  references, and faults are unaffected.
- Disposition: amend MODEL.md B4 to state that list items
  inside a definition are recorded as subdivisions of the
  host section, or fix the generator to skip subdivisions
  inside definitions. Recommend amending: the subdivision
  list is a structural inventory, but the count should be
  described as what it is.

### MA-8. Links with unhandled href forms are dropped from the reference data entirely

- Class: R1 says a `bcl:link` with a href that is neither
  `/legislation/...` nor `http` "is recorded in the anomaly
  list." It is (2 of the 504 anomalies), but unlike an
  unresolved `/legislation/` target, which is recorded as
  an external reference and faults, an unhandled href is
  recorded nowhere as a reference: it vanishes from counts
  and fault lists.
- Evidence: href `03026_00` (a relative document-id form,
  in `03026_00_multi`) and href `` (empty), one each.
  These are the only two non-`/legislation/`, non-`http`
  hrefs in the corpus (full href census).
- Impact: 2 references; no count moves visibly.
- Disposition: amend MODEL.md R1 to say such links are
  dropped after anomaly recording, or fix the generator to
  record them as named external references. Recommend
  amending; the class is two links.

### MA-9. In-content editorial elements (`bcl:hnote`, `bcl:editorialnote`) are excluded by structure, not by the mechanism B7 / T6 state

- Class: MODEL.md B7 and T6 rest the exclusion of
  historical and editorial material on its living in front
  matter or separate subdirs. That is not where all of it
  lives. There are 14,067 `bcl:hnote` elements inside
  content, direct children of sections, subsections, and
  subrules: amendment credits such as "[en. B.C. Reg.
  106/2002, s. 1 (a).]" (`337_95`) and "[am. B.C. Regs.
  253/2022, s. 1; 94/2026, s. (c).]" (`105_2022`). There
  are 222 `bcl:editorialnote` elements inside content,
  including the status notes "[Note: See Table of
  Legislative Changes for the status of sections 63 to
  188.]" (`04045_01`, also `14016`, `24022`, `22018`).
- Why the outcome is still right: an `hnote` has no element
  children at all (its text is bare character data, never
  in a `bcl:text`), and an `editorialnote`'s text sits in
  an `in:em` child; the extractor reads only `bcl:text`
  and `oasis:line`, and neither element can contain a
  `bcl:link` or `in:term`. Verified: 0 of 14,067 hnotes
  contain a spelled-out "section N" citation, and
  `04045_01` records no frontmatter-sited internal
  references from its status notes. The related
  `conseqhead` blocks were checked: their own `bcl:text`
  is only the heading "Consequential Amendments," their
  notes are `editorialnote` / `conseqnote` (unread), and
  their tables fall in the table class as B6 requires.
- Impact: none on counts or faults. The risk is
  documentary: MODEL.md's stated reason is wrong, so a
  future source change (an hnote gaining a `bcl:text`
  child) would silently start extracting amendment credits
  as references, and no rule would flag it.
- Disposition: amend MODEL.md B7 to name `bcl:hnote` and
  `bcl:editorialnote` as in-content editorial elements,
  excluded because their text never appears in `bcl:text`
  and they carry no tagged references. No generator
  change; optionally, drop both elements explicitly in the
  walker so the exclusion is by rule, not by accident.

### MA-10. Small unmodeled text containers are read as ordinary host text: footnotes, preambles, heading links

- Class: elements MODEL.md never mentions whose content
  the generator treats as text of whatever contains them.
  `bcl:footnote` (119 elements, 62 in schedules, 53 direct
  children of content, 4 in table lines): their `bcl:text`
  is buffered into the host section's text, so a citation
  in a footnote is extracted and sited at the host section;
  19 footnote texts contain a "section N" pattern.
  `bcl:preamble` (34 documents, direct child of content):
  its text is read as frontmatter. `bcl:link` inside
  `bcl:marginalnote` (7 elements): dropped with the
  heading, consistent with B2's "a heading, not text" but
  nowhere stated for links.
- Impact: at most a few dozen references, all sited
  plausibly; no fault class changes.
- Disposition: amend MODEL.md (B2 / B7) to name these
  three treatments. No generator change recommended.

## Sampled and found correctly handled

- Sections inside tables: none exist. Ancestor census over
  all 55,743 `bcl:section` elements shows no `oasis:table`
  ancestor; B6's premise holds structurally. Sections
  inside forms do exist (20) and are counted as sections
  exactly as T5 prescribes (e.g. `1_98`, form section 45).
- Schedule placement variants: schedules nested in parts
  and divisions (50), parts and divisions inside schedules
  (21), schedules inside schedules (none). Context is
  assigned in document order in all shapes found.
- Multi-part documents: 39 `_multi` documents hold 2 to 59
  content elements each (largest `07043_00_multi`, 59).
  The generator iterates every content element and its
  schedule counter runs per document, not per content
  element, so schedule numbering does not restart between
  parts.
- Combined and decorated labels: about 2,071 labels are
  ranges or similarly decorated ("21-27" in `21019`,
  "4-31", "38-39", "40-43" in `96006_01`, five ranges in
  `sup00600`), including 96 `bcl:num` elements whose text
  is wrapped in `in:em` or split by `in:br` ("62-90",
  "7.101-7.104"); all are recorded verbatim, as I2
  requires. Trailing-period labels ("1.", `02029_01`
  schedule 1) are kept as printed, per I3.
- Editorial exclusions that are by rule: all 23,247
  `in:desc` elements are dropped before text extraction,
  including 2 `bcl:link` elements inside them; all 1,551
  `reg:provisionsnote` elements are excluded, taking their
  2,121 `bcl:link` elements with them, per B7.
  `act:repealedtext` (318) sits in front matter and is
  never walked.
- Definitions: the first-`in:term` rule (B5) matches the
  source shape; the 8 definitions with no `in:term` in the
  anomalies are exactly the corpus census of that class;
  the 13 longest recorded terms (e.g. "lease or agreement
  for lease for a term not exceeding 3 years if there is
  actual occupation...", `96250_00_multi`) are genuine
  source terms, not capture overruns. Definitions inside
  tables form no entries, per B6.
- Unnumbered subdivisions: the 494 anomaly entries
  (paragraph 309, subparagraph 114, subsection 51, clause
  20) were sampled; they are unnumbered list items in
  reprinted texts, oaths, forms, land descriptions, and
  lead-ins ("In this regulation:"), and B4's no-entry
  treatment is right for them.
- Metadata consistency: every regulation's `reg:regnum`
  matches its document id (0 mismatches in 2,573).
  Act chapter/year elements differ from document ids only
  for special id shapes (`rep` / `tc` suffixes, `r15001`,
  `r16001`, `vanch_00_multi`, `00_`-prefixed ids,
  `801738368`), and the generator never reads the chapter
  or year elements, so there is no impact.
- Section attributes: across all 55,743 sections the only
  attributes are `id` (all) and `toc` (709). No
  status or in-force attribute exists on sections, which
  supports T3's premise; the root-status census (see
  MA-4) likewise shows no document that is both Repealed
  and possessed of content.
- Inline wrappers: `in:a` (13,441) carries only name
  anchors and web / ftp links in tables and headings, not
  instrument references; `in:doc` (34,302) is a
  transparent wrapper with no attributes, and the 365
  `bcl:link` elements inside it are recorded. Neither is a
  missed reference layer.
