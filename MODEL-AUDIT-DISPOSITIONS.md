# Model audit: dispositions

How each finding of MODEL-AUDIT.md (Dec 9, 2026) was closed
before this repository was judged complete. Every finding
is listed; none is left open. Where a fix changed the
generator, the golden corpus was re-run (4 of 4 pass) and
the precision sample was redrawn and re-judged on the final
generator. Where a fix changed a model rule, MODEL.md
carries the corrected rule and cites the finding.

## Generator fixes

- MA-1, the court-rules block family (`bcl:rule`,
  `bcl:subrule`) unmodeled: FIXED. MODEL.md gained rule
  B8. `bcl:rule` is a section-level unit, `bcl:subrule` a
  subdivision (`sr:`), and "rule N" citations are extracted
  in the nine court-rules instruments under the same
  classification rules as section citations. The section
  count rose by exactly the audit's census of rules (335,
  to 56,078), and the four instruments that recorded zero
  sections now record their rules. The audit's side note
  on `10_311_76a` (a second copy of the Patients Property
  Act Rules) is recorded here: it is a distinct document
  in the source tree, crawled as its own instrument like
  every other document; the corpus does not merge source
  documents.
- MA-2, sections with an empty `bcl:num` escaping the
  anomaly list: FIXED. The anomaly fires whenever the
  normalized label is empty, not only when the element is
  absent. The anomaly count rose by exactly the audit's
  census (93, to 597); no counts moved.
- MA-5, six of the ten named-not-in-index external faults
  were alias gaps: FIXED. MODEL.md rule A5 now states the
  stem matching: a document whose id carries a `rep` or
  `tc` suffix or a trailing letter is reachable under its
  plain numeric stem and the stem's `_01` and `_00` forms,
  registered only when the stem is not itself a real
  document id. Named-not-in-index faults fell from 10 to
  4; the remaining four all target document id 12037_00,
  which does not exist in the collection, as the audit
  found. The audit recommended a golden case for a
  `rep`-suffixed target; none was added. The fix is
  verified instead by the fault-list change itself and by
  the independent verifier's recount, and the gap is
  recorded here rather than silently skipped.

## MODEL.md amendments (no generator change)

- MA-3, numbering restarts inside a single schedule
  element: CARRIED AS A STATED LIMIT. MODEL.md T2 now
  states that identity is per schedule element, that
  repeated numbering inside one element is not
  distinguished (the XML carries no marker to split on),
  that existence verdicts are unaffected, and that
  positions inside such schedules can conflate runs. The
  README limits carry the same statement, and the
  duplicates paragraph in Results points at it.
- MA-4, rule A4 defined stubs more narrowly than the
  corpus: AMENDED. A4 now defines the stub by the absence
  of a content element and records the status census
  (Repealed 1,095; "See Regulations Point in Time" 177;
  "Title Change" 42; Replaced 8; Expired 2; no status 8).
- MA-6, citations in `bcl:lefttext` and `bcl:centertext`
  outside forms never extracted, against B3's wording:
  AMENDED. B3 and T5 now declare the gap for schedule
  front matter generally, not only for forms, and the
  README limits state it. The audit's alternative (scan
  those elements) was not taken: it would change the
  measured-precision layer for a recall gain the repo
  nowhere claims.
- MA-7, list items inside definitions recorded as host
  subdivisions, B4 silent: AMENDED. B4 now states the
  treatment and that the subdivision count includes them.
- MA-8, links with unhandled href forms vanish from the
  reference data: AMENDED. R1 now states such a link is
  recorded in the anomaly list and dropped (two links in
  the corpus).
- MA-9, `bcl:hnote` and `bcl:editorialnote` excluded by
  structure rather than by B7's stated mechanism:
  AMENDED. B7 now names both elements, where they live,
  and why the exclusion holds (their text never appears
  in a `bcl:text` element and they carry no tagged
  references), including the audit's verification that no
  hnote contains a spelled-out citation.
- MA-10, footnotes, preambles, and marginal-note links
  unmodeled: AMENDED. B2 states that a link inside a
  marginal note is dropped with the heading; B7 states
  that preamble text is read as front matter and footnote
  text as host text.

## Audit's confirmed facts

The audit tested and confirmed the coordinator's context
facts (1,332 stubs, 8 definitions with no `in:term`, the
local-scope definition check, combined labels recorded
verbatim, the `reg:provisionsnote` exclusion) and listed
eleven further classes as sampled and correctly handled,
including the per-document schedule counter across
multi-part documents, the `in:desc` exclusion, and the
regulation-number consistency census (2,573 of 2,573).
Those stand as audit evidence; no disposition is needed.
