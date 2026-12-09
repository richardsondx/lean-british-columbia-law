# Golden corpus: British Columbia

Hand-written expected structure and references for a few BC
instruments, written from the raw official CiviX XML only (King's
Printer for British Columbia, BC Laws), by an author who is not the
generator's author and who used no generator code. The generator
must reproduce each file exactly. All fetches were made on
Dec 9, 2026, from
`https://www.bclaws.gov.bc.ca/civix/document/id/complete/statreg/{docId}/xml`
with a browser User-Agent. Working copies of the fetched XML are in
`../golden-scratch/` (not committed).

Modeling rules applied: the program's declared rules as given to
the corpus author (canonical keys, `(ctx, label)` section identity
with `schN` for the Nth `bcl:schedule`, subdivision forms
`ss:`/`p:`/`sp:`/`cl:`/`scl:`/`def:`, tagged `bcl:link` external
references, tagged `in:term` definition references outside
`bcl:definition`, internal references extracted from `bcl:text`,
table references classed separately, editorial notes excluded).

## Case 96113: Employment Standards Act

- docId `96113_01`, case key `96113`
- Source: https://www.bclaws.gov.bc.ca/civix/document/id/complete/statreg/96113_01/xml
- Counts: 157 sections, 1,238 subdivisions, 58 definitions,
  245 internal references, 53 external references, 11 definition
  references, 5 table internal references.
- Faults: 0 internal; 13 external (every federal `http` link, see
  below); 7 definition references.
- Block types covered: 14 `bcl:part` elements, sections,
  subsections, paragraphs, subparagraphs, definitions (all 58 in
  s. 1), tagged external links (both `/legislation/` and federal
  `http` forms), internal text citations (single, list, and range
  forms), 11 `oasis:table` elements, of which the two tables in
  s. 3 carry internal citations (read from `oasis:line`, see
  surprises). No schedule, no provisionsnote in this document.
- External faults: all 13 `http` references point to federal
  statutes at laws-lois.justice.gc.ca / laws.justice.gc.ca. They
  are faults by the declared definition (outside the BC Laws
  statreg collection by design). Every one of the 20 distinct
  `/legislation/` targets in this case was fetched on Dec 9, 2026
  and returned HTTP 200, so none is a fault.

## Case 196_2023: Ecological Reserve Regulation

- docId `196_2023`, case key `196_2023`
- Source: https://www.bclaws.gov.bc.ca/civix/document/id/complete/statreg/196_2023/xml
- Counts: 7 sections, 79 subdivisions, 19 definitions,
  4 internal references, 31 external references, 0 definition
  references. No faults of any kind.
- Block types covered: regulation structure, definitions,
  subsections, paragraphs, subparagraphs, one `bcl:schedule`
  whose content is 22 unnumbered `bcl:lefttext` entries, each
  carrying a tagged link (all to canonical key `00017`), recorded
  at site `sch1:frontmatter`. No `oasis:table` in this document.
- Exclusion: the `reg:provisionsnote` carries one link, to
  `/legislation/96103_01` (Ecological Reserve Act). It is
  editorial apparatus and is excluded entirely, as declared.
- The schedule's lefttext entries read "continued under
  section 1 (1) of the Protected Areas of British Columbia Act".
  Those citations are not in `bcl:text`, and they name another
  Act, so they are not internal references on either ground.

## Case 292_96: Adoption Agency Regulation (numbering restart)

- docId `292_96`, case key `292_96`
- Source: https://www.bclaws.gov.bc.ca/civix/document/id/complete/statreg/292_96/xml
- Counts: 18 sections, 162 subdivisions, 6 definitions,
  10 internal references, 4 external references, 0 definition
  references. No faults of any kind.
- Why this case: the task's candidate, Business Corporations Act
  docId `02057_00_multi`, was fetched in full and has no
  `bcl:schedule` element at all (511 sections, all body); its
  part documents `02057_01` and `02057_02` also contain no
  schedule sections. The restart case was therefore changed, as
  the task allowed, to this regulation, found by probing
  regulations listed under the Adoption Act folder.
- The restart: body sections run 1 to 15 (`ctx` `body`), then the
  second `bcl:schedule` element (`ctx` `sch2`) contains sections
  numbered 1, 2, 3 again. Section identity `(ctx, label)` keeps
  `body:1` and `sch2:1` distinct. The first schedule (`sch1`)
  holds a form (`bcl:form`) and no sections.
- Block types covered: two schedules, a form, 6 `oasis:table`
  elements (form tables; they contain no references of any
  class, so all `tableRefs` lists are empty), definitions,
  subsections, paragraphs, subparagraphs, tagged external links.
- Exclusion: the `reg:provisionsnote` carries one link, to
  `/legislation/96005_01` (Adoption Act); excluded as editorial
  apparatus.
- Ambiguities in the sch1 form, both left out and recorded here:
  a `bcl:lefttext` in the form cites "section 4 (1) of the
  Adoption Agency Regulation" (this regulation, named by its own
  title), and a `bcl:centertext` reads "(section 5 (1) (c))".
  Neither element is `bcl:text`, so under the declared text rule
  neither is an internal reference.
- The 14 `bcl:hnote` amendment credits ("[am. B.C. Reg. 211/2015,
  s. 1.]" and similar) are not `bcl:text` and use `s.`/`ss.`
  forms; they contribute nothing.
- Citations of the form "sections 60 to 66 of the Act" in
  sch2 ss. 1 and 2 name the parent Act (the Adoption Act) and
  are not internal; likewise "section 54 of the Act" in s. 5
  and "of the Act" citations in s. 9.

## Case 96103: Ecological Reserve Act (second complete Act)

- docId `96103_01`, case key `96103`
- Source: https://www.bclaws.gov.bc.ca/civix/document/id/complete/statreg/96103_01/xml
- Counts: 19 sections, 94 subdivisions, 5 definitions,
  20 internal references, 21 external references, 1 definition
  reference.
- Faults: 1 definition reference (`body:6.5`, "appeal board",
  see surprises); no internal or external faults. All 15
  distinct `/legislation/` targets were fetched on Dec 9, 2026
  and returned HTTP 200.
- Block types covered: definitions, subsections, paragraphs,
  tagged external links, internal text citations including a
  decimal range ("sections 6.2 to 6.4" in s. 6.1, expanded to
  6.2, 6.3, 6.4). No schedule and no `oasis:table` in this
  document.

## Judgments and ambiguities (all cases)

- "Of the Act" in a regulation means the parent Act, a different
  instrument: citations "section 5.1 (1) of the Act" (196_2023
  ss. 2, 4, 6), "section 54 of the Act" (292_96 s. 5), "of the
  Act" citations in 292_96 s. 9 and sch2 ss. 1-2 are not
  internal.
- List items that inherit a named Act from a lead-in sentence in
  a separate text block are not internal: Employment Standards
  Act s. 103 opens "The following provisions of the
  Administrative Tribunals Act apply to the tribunal:" and the
  21 following "section N ;" items are that Act's provisions;
  Ecological Reserve Act s. 6.5 does the same for the
  Environmental Management Act (items 93.1, 94, 96, 97, 98, 101,
  102 (2), 103). Both lists are excluded in full and recorded
  here. Contrast Employment Standards Act s. 3, whose list
  lead-in says "provisions of this Act": those 26 items are
  internal.
- Employment Standards Act s. 75: "section 44 (2) and (3) of
  that Act", where "that Act" is the Freedom of Information and
  Protection of Privacy Act named earlier in the same sentence:
  not internal.
- Hand-expanded lists whose later items hide behind subsection
  qualifiers: the definition of "determination" in s. 1 of the
  Employment Standards Act ("section 30 (2), 66, 68 (3), 73,
  74 (5), 76 (2), (3) or (8), 79, 80 (3), 100 or 119") expands
  to 30, 66, 68, 73, 74, 76, 79, 80, 100, 119 (the "(2), (3) or
  (8)" after 76 are subsections of s. 76). "section 37 (4),
  (5) or (6) or 40" (ss. 1 and 42) expands to 37 and 40.
  "section 85 (1) (b) to (d) or 109 (1) (e) or (f)" (s. 120)
  expands to 85 and 109.
- False positive avoided: s. 40 of the Employment Standards Act
  reads "section 37, 1 1/2 times the employee's regular wage":
  the ", 1" belongs to the fraction, not to a citation list.
  Only s. 37 is recorded.

## Surprises in the source XML

- Combined section labels: the Employment Standards Act carries
  three sections whose `bcl:num` text is literally "69-70",
  "107-108", and "128-129" (each a repealed pair carried as one
  section element). Labels are recorded verbatim, so the body
  has no separate sections 69, 70, 107, 108, 128, or 129.
- One unnumbered subdivision: in s. 3 of the Employment
  Standards Act, a `bcl:paragraph` element (the list "section 3
  (2); section 3 (2.1); ...") has no `bcl:num` child, so no
  `p:(...)` entry can be formed for it. It is omitted from the
  section's `subs` (hence 1,238 subdivisions, not 1,239); its
  text still contributes internal references at site `body:3`.
- A definition containing a second tagged term: the definition
  of "director" in s. 1 of the Employment Standards Act uses
  `in:term` for "director" a second time inside its own text.
  The definition's term is the first `in:term`, and the second
  is inside a `bcl:definition`, so it is not a definition
  reference.
- Table text is not `bcl:text`: `oasis:table` cells carry their
  text in `oasis:line` elements. Internal table citations were
  therefore read from `oasis:line` contents; without that, the
  declared `tableRefs.internal` class could never be non-empty.
  No table in any case contains a `bcl:link` or an `in:term`,
  so `tableRefs.external` and `tableRefs.defRefs` are empty in
  all four cases.
- A stray prefix in a link target: the Ecological Reserve Act
  links once to `/legislation/00_96292_01`. The document exists
  under that exact id (HTTP 200 on Dec 9, 2026); its canonical
  key is recorded as `96292` after stripping the stray `00_`
  prefix and the `_01` part suffix.
- A term defined in running text, not in a `bcl:definition`:
  "appeal board" in s. 6.5 of the Ecological Reserve Act ("In
  this section, appeal board means the Environmental Appeal
  Board..."). Its tagged use is therefore a definition-reference
  fault under the declared rules, since `defs` holds only
  `bcl:definition` terms.
- Seven tagged terms in the Employment Standards Act are never
  defined in a `bcl:definition`: "arbitration board" (s. 3),
  "light work" (s. 9), "consumer price index" (s. 16.2),
  "administrator" (s. 19), "specified health practitioner"
  (s. 52.12), "week of layoff" (s. 62), and "party" (s. 76.1).
  They are the case's 7 definition-reference faults.
- Editorial `in:desc` bracket notes sit inside `bcl:text` (57 in
  the Employment Standards Act, e.g. "[when provisions of
  collective agreement replace requirements of this Act]").
  Their contents are dropped before citation extraction, as
  declared; none contains a section citation.
- Decimal labels go three places: the Employment Standards Act
  has a section 52.121, and the Ecological Reserve Act has
  sections 7.01 and 7.1 side by side.
