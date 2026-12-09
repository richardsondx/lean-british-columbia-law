# MODEL.md: modeling assumptions for the British Columbia generator

This register declares, in writing, what the generator
(`tools/generate.py`) assumes about the British Columbia
source: what each block type in the CiviX XML means, what a
reference belongs to, how labels are compared, and what is
excluded and why. It is the register the verification
standard requires (see CHARTER.md). Every rule here is tested
by the golden corpus (`golden/`, hand-written from the raw
XML by an agent who is not the generator's author) or by the
model audit, or is named open in the README limits.

The source: BC Laws, King's Printer for British Columbia,
the CiviX Server API at https://www.bclaws.gov.bc.ca.
Documents are the raw XML form
(`/civix/document/id/complete/statreg/{docId}/xml`) of the
consolidated instruments in the public `statreg` collection.
The online consolidation is unofficial; the corpus was
fetched on Dec 9, 2026, and each document's own currency
information is part of its XML.

## A. Source and scope rules

- A1 (collection). The corpus is the `statreg` index: the
  Acts in the root A to Z listing and, under each Act's
  folder, the documents in its "Regulations" subdir. The
  separate `psl` index (private, special and local statutes)
  is a different collection and is out of scope. Root-level
  documents (Tables of Legislative Changes, the user guide)
  and the media dir are out of scope.
- A2 (one instrument, one document). An Act folder's own XML
  document is the Act. A folder with an "Act" subdir holding
  a document whose id ends `_multi` is a multi-part Act: the
  multi document is the Act, and the part documents and the
  .htm table of contents are not separate instruments. A
  folder with an "Act" subdir holding exactly one part
  document and no multi document is read through that part.
  A "Supplement" subdir's XML document is a separate
  instrument (the supplement is printed as its own enactment
  text). Subdirs for tables of legislative changes, tables of
  concordance, historical tables, and point-in-time versions
  are not law text of the current consolidation and are not
  fetched. Subdirs holding only PDF documents (for example
  Reciprocating Jurisdiction Orders) carry no XML and are
  out of scope, named here.
- A3 (documentless folders). A folder may hold no Act
  document at all (an amending Act published only through
  its regulations). Its regulations are still in scope; the
  missing Act is recorded in the crawl notes, not silently
  dropped.
- A4 (stubs). A document with no content element is a
  stub: it is in the corpus as an instrument with no
  sections, no definitions, and no references, and it is
  counted as a stub wherever counts appear. (Amended after
  the model audit, MA-4: the first draft defined the stub
  by `status="Repealed"`, but the corpus's 1,332
  content-less documents carry several statuses: Repealed
  1,095, "See Regulations Point in Time" 177, "Title
  Change" 42, Replaced 8, Expired 2, and 8 with no status
  attribute. The absence of content is the operative fact
  in every case.) A document with content is read in full
  whatever its status attribute says; the census records
  every status value found.
- A5 (identity of an instrument). An instrument's canonical
  key: for an Act, the 5-digit component of its document id
  (`96113_01` -> `96113`, `02057_00_multi` -> `02057`,
  `21025` -> `21025`, a supplement keeps its document id,
  e.g. `sup00600`); for a regulation, its full document id
  (`196_2023`, `364_97`). One exception, forced by the
  source: two Acts can share a year-and-chapter number
  (the Greater Vancouver Water District Act, SBC 1924
  c. 22, document `24022_01`, and the Anti-Racism Act,
  SBC 2024 c. 22, document `24022`). Where stripped keys
  would collide, the documents keep their full document
  ids as keys, so every key names exactly one instrument.
  The instrument index in
  `BcLaw/Index.lean` is the list of canonical keys in crawl
  order (Acts and their regulations interleaved as crawled).
  Link targets are matched under more forms than the key
  itself: a document whose id carries a suffix the key
  keeps (a `rep` or `tc` suffix, or a trailing letter, as
  in `96128rep_01` and `14034a`) is also reachable under
  its plain numeric stem and the stem's `_01` and `_00`
  forms, because the source's own links cite it that way;
  a stem form is registered only when it is not itself
  another document's id, so no live id is shadowed (model
  audit MA-5).

## B. Block rules: what each element means

The content of an Act is `act:content`; of a regulation,
`reg:content`. Inside content, in the `bcl` namespace:

- B1 (parts and divisions). `bcl:part` and `bcl:division`
  group sections. They do not restart numbering and do not
  change a section's context.
- B2 (sections). `bcl:section` is a section. Its label is
  the text of its direct `bcl:num` child, whitespace
  normalized. A section whose label is empty (no
  `bcl:num`, or a `bcl:num` with no text: the source uses
  a self-closing `<bcl:num />` for unnumbered items) is
  recorded with the empty label and counted in the
  generator's anomaly list for the model audit (model
  audit MA-2). `bcl:marginalnote` is a heading, not text;
  a `bcl:link` inside a marginal note is dropped with the
  heading (model audit MA-10).
- B3 (schedules). `bcl:schedule` opens a schedule context:
  the Nth schedule element of the document (in document
  order) gives context `schN` to the sections inside it.
  Numbering restarts inside a schedule, which is why
  context is part of a section's identity (rule I1).
  Unnumbered schedule text (for example `bcl:lefttext`
  entries that name parks or orders) belongs to the
  schedule: its tagged references are sited
  `schN:frontmatter`. Pattern-extracted citations are read
  only from `bcl:text` elements (and `oasis:line` for the
  table class), so a citation that appears only in
  `bcl:lefttext` or `bcl:centertext` is not extracted;
  that gap is declared here and at T5, and stated in the
  README limits (model audit MA-6).
- B4 (subdivisions). Inside a section, in document order:
  `bcl:subsection` -> `ss:(<num>)`, `bcl:paragraph` ->
  `p:(<num>)`, `bcl:subparagraph` -> `sp:(<num>)`,
  `bcl:clause` -> `cl:(<num>)`, `bcl:subclause` ->
  `scl:(<num>)`, where `<num>` is the element's own
  `bcl:num` text; `bcl:definition` -> `def:<term>`. A
  subdivision element with no `bcl:num` forms no entry (its
  text is still read for references). Subdivisions inside a
  table (B6) form no entries. List items inside a
  `bcl:definition` (the (a), (b) items of a definition's
  own text, whose `bcl:paragraph` parent is the definition)
  are recorded as subdivisions of the host section; the
  subdivision count is a structural inventory and includes
  them (model audit MA-7).
- B5 (definitions). A `bcl:definition` defines the term in
  its first `in:term` descendant. The instrument's `defs`
  list is those terms, lowercased, in document order,
  duplicates kept. Further `in:term` elements inside the
  same definition are not separate definitions and are not
  definition references.
- B6 (tables). An `oasis:table` is a table. References of
  every kind inside a table are the table class: they are
  counted and listed separately (`results/table-refs.csv`)
  and never enter the instrument's reference lists or the
  Lean data. Table cell text lives in `oasis:line` elements,
  which are read for the table class only. Table rows form
  no sections or subdivisions.
- B7 (editorial notes). `in:desc` elements are the King's
  Printer's bracketed editorial descriptions; their content
  is dropped before any text is read for references.
  `reg:provisionsnote` (and any act-side equivalent) is an
  editorial note naming the enactment's authority: it is
  excluded from reference extraction entirely. Historical
  and amendment material printed as part of a document's
  front matter (before its content element) is not law
  text and is not read. Two editorial elements live inside
  content, not front matter (model audit MA-9):
  `bcl:hnote` (amendment credits, 14,067 elements) and
  `bcl:editorialnote` (status notes, 222). They are
  excluded because their text never appears in a
  `bcl:text` element (an hnote's text is bare character
  data; an editorial note's sits in an `in:em` child) and
  neither can carry a `bcl:link` or `in:term`; the audit
  verified no hnote contains a spelled-out citation.
  `bcl:preamble` text is read as front matter, and
  `bcl:footnote` text is read as text of the host section
  (model audit MA-10).

- B8 (court rules). Nine regulations are court rules
  whose numbered unit is a rule, not a section:
  `bcl:rule` is a section-level unit, with its label from
  its direct `bcl:num` child and the same context rules
  as a section, and `bcl:subrule` is a subdivision,
  `sr:(<num>)`. In an instrument that has rules, citations
  of the form "rule N" are extracted as internal
  references to rule labels under the same classification
  rules as section citations (R3), except that ranges
  record their endpoints only. (Added after the model
  audit, MA-1: the first draft of this register did not
  name the family, and the nine instruments recorded
  almost no structure.)

## T. Block attribution: what a reference belongs to

- T1 (ordinary text). A reference in a section belongs to
  the host instrument and is checked against it (internal)
  or against the index (external), wherever the section
  sits, body or schedule.
- T2 (schedules reprinting other instruments). A schedule
  that reprints another instrument's text keeps the
  schedule's context: its internal references are checked
  within the schedule context only, and its tagged links
  are the reprinted text's external references, recorded
  as the host instrument's with the schedule site. This
  mirrors the federal and Ontario treatment of reprint
  schedules. One limit is stated plainly (model audit
  MA-3): identity is per schedule element. A single
  schedule element can reprint several texts, each
  restarting its numbering at 1; the runs are not
  distinguished, because the XML carries no marker to
  split them on. Existence checks (the fault verdicts)
  are unaffected; positions (R6) inside such a schedule
  can conflate the runs, and the duplicates list is where
  the collisions are reported.
- T3 (amendments not in force). British Columbia
  consolidations do not carry a separate
  amendments-not-in-force block of the Ontario kind: an
  enactment not yet in force is either absent from the
  consolidation or printed as ordinary sections of it.
  Where a section's own text marks it as not in force, it
  is still a section of the host instrument. (Tested by
  the model audit against the corpus census of section
  attributes and status values.)
- T4 (related provisions). There is no related-provisions
  block type in the CiviX XML: provisions of one instrument
  printed inside another appear, if at all, as schedule
  text and fall under T2.
- T5 (forms). A form printed in a schedule is schedule
  text: numbered items inside a form are sections only if
  the XML marks them `bcl:section`; form text that is not
  in a section is sited `schN:frontmatter`, and citations
  in non-`bcl:text` form elements (for example a form's
  `bcl:lefttext` or `bcl:centertext`) are not extracted;
  the golden corpus names the known instances. The same
  gap applies outside forms, to schedule front matter
  generally (B3, model audit MA-6).
- T6 (historical notes). Point-in-time and historical
  material lives in separate CiviX subdirs (A2), not in
  the consolidated document, so no in-document historical
  block needs an attribution rule. Amendment credits in
  front matter fall under B7.

## I. Identity and label rules

- I1 (section identity). A section's identity is the pair
  (context, label): context `body`, or `schN` for the Nth
  schedule. The Lean kernel compares the same pairs
  (`BcLaw/Basic.lean`, `sectionIds`).
- I2 (combined labels). The CiviX XML gives every section
  its own element, so a combined designation appears only
  where the source itself prints one section element with
  a combined `bcl:num` (repealed pairs such as "69-70" in
  the Employment Standards Act). Such a label is recorded
  exactly as printed: the source makes it one section, and
  British Columbia publishes no second language version to
  compare it against. This is the declared British
  Columbia difference from the federal combined-label rule.
  A citation that names one half of a combined label does
  not resolve to it, and the resulting fault is a true
  statement about the printed consolidation.
- I3 (label comparison). Labels compare as exact strings
  after whitespace normalization. "7.01" and "7.1" are
  different sections, as printed in the source.

## R. Reference rules

- R1 (external references, tagged). A `bcl:link` with an
  `xlink:href` of `/legislation/<id>` is an external
  reference to the British Columbia document `<id>`,
  canonicalized by rule A5 (a stray prefix component, as
  in `/legislation/00_96292_01`, canonicalizes to the
  5-digit component). A `bcl:link` whose href is an
  `http` address is an external reference whose target is
  the address as written; such targets (federal statutes,
  other jurisdictions) are outside the index by design and
  are faults of the index check, broken out in the
  results. A link with any other href form is recorded in
  the anomaly list and dropped: it is not recorded as a
  reference (two such links exist in the corpus; model
  audit MA-8).
- R2 (definition references, tagged). An `in:term` element
  outside any `bcl:definition` is a use of a defined term:
  a definition reference whose target is the term's text,
  lowercased. The check is local scope: a term defined
  only in another instrument is a fault here by design.
- R3 (internal references, extracted). References to
  sections of the same instrument are not tagged in the
  CiviX XML. They are extracted from the running text (the
  `bcl:text` descendants of a section, in document order,
  `in:desc` dropped, a `bcl:link` contributing its visible
  text) by these patterns: "section N" / "sections N",
  with ranges "sections N to M" and lists "sections N, M
  and K" expanded to each label named. A citation is
  internal only when it names no other instrument:
  "of this Act", "of this regulation", or no instrument
  phrase. A citation followed by "of the <name> Act /
  Regulation / Code" is not internal (it is the external
  reference the adjacent `bcl:link` tags, or an untagged
  external citation under R4). In a regulation, "section N
  of the Act" names the enabling Act, not the regulation,
  and is not internal. An anaphoric citation ("of that
  Act") is not internal. A citation inside a lead-in list
  whose lead-in names another instrument's provisions is
  not internal. Subsection-only citations ("subsection
  (2)") name no section and are not recorded. The
  extraction is code, not proof: its precision is measured
  on a hand-judged sample (`tools/precision.py`,
  `results/precision.json`) and stated wherever its counts
  appear.
- R4 (untagged external citations). A citation of the form
  "section N of the <name> Act / Regulation / Code" with
  no adjacent `bcl:link` names another instrument, so it
  is never an internal reference; but it is not recorded
  as an external reference either. The recorded external
  class is the tagged class (R1) only: an untagged name
  cannot be resolved to an index entry with the certainty
  the proved layer requires, and British Columbia tags
  its instrument references as a rule. The classification
  still matters, and the precision measurement (R3) judges
  it: a citation wrongly taken as internal because its
  instrument phrase was missed is a precision error.
- R5 (sites). A reference's site is `ctx:label` of the
  section it sits in; in unnumbered schedule text,
  `schN:frontmatter`; before the first section,
  `frontmatter`.
- R6 (positions). Each recorded reference carries the
  position of its target in the list it must be found in:
  the instrument's own section identities for internal
  references, the corpus index for external references,
  the instrument's `defs` for definition references. A
  target that is not in its list carries the list's length
  as its position, which is out of range. The Lean kernel
  then checks each reference with one list lookup and one
  comparison; the theorems in `Gen/` prove the stated
  fault lists are exactly the faults of the recorded data.

## E. Exclusions

- E1. The `psl` index (A1). E2. Tables of legislative
  changes, concordance and historical tables, point-in-time
  versions (A2): earlier or auxiliary states of the law,
  not the current consolidation. E3. PDF-only subdir
  content (A2). E4. The part documents of a multi-part Act
  when the multi document is used (A2): the same text,
  split. E5. References inside tables (B6): a class of
  their own, never mixed into the proved classes. E6.
  Editorial notes (B7). E7. The rules layer: not in this
  repo, as in the federal, Ontario, and Alberta repos.

## Precision measurement (final extractor)

Sample: 120 of 59,525 extracted internal references, seed
20261209, every item read by hand against its citing
section. Result: 115 of 120 correct (95.8 percent). The
five wrong items, kept as named residual error classes:

- a list of another Act's sections governed by a clause
  naming that Act before the list ("the administration of
  the Safety Standards Act, except for sections ...";
  "the Utilities Commission Act, other than sections ...";
  "the following provisions of NI 62-104 ...: sections
  ..."), where the instrument phrase does not follow the
  citation in any pattern the extractor reads;
- "a section 127 agreement", a term of art for an
  agreement under the enabling Act's section 127, recorded
  against a regulation that has no section 127;
- "Section 5.1 of the LPP", a section of a named plan
  document cited by acronym, recorded as internal.

Earlier samples in the measurement rounds found further
classes, each fixed in the extractor and confirmed against
the golden corpus (4 of 4 pass after every fix): multi-group
citations with an optional "sections" keyword after a
separator; "of the federal ..." in any form; instrument
names with a leading comma, "respectively", plural type
words, "Instrument" and "Plan" as type words, and
parentheses inside a name; "(provisions|sections) of the
Act", "of the former Act", "of that Act", and "of Parts N
(and M) of the <Name>" lead-ins setting the non-internal
default (the former and that forms in Acts as well as
regulations); a capital "Section" followed by a comma and
a capital as a land description; "of the Code" dropped
unless the citing instrument's own title ends in "Code";
"section N of Schedule K" targeting the schK context,
unless the schedule belongs to another named instrument;
an editorial bracket, an intervening second citation
("..., and section 37 (3), of the X Act"), or an "except
section N" clause between a list and its instrument
phrase; stacked qualifiers after a list item ("(2) (a) or
(b)") consumed before the phrase is classified; and
"rule N" citations in the nine court-rules instruments
(B8). Classes found in samples and carried unfixed,
because each is a rare source shape rather than a pattern
defect: citations to a regulation by its "B.C. Reg.
NNN/YY" number (concentrated in B.C. Reg. 262/70 and its
historical front matter); a subsection number printed
without parentheses ("section 19 1 of the Act"); an
instrument name carried in markup the text extraction
drops, leaving "section 73 of the ,"; a contravention list
governed by "contraventions of the Act" in a preceding
clause; sections of a named treaty chapter or plan
document; and one garbled source text ("section 1, 5 or
25 2 of the Hospital Act", 334_79 s. 16), to which no rule
was fitted.
