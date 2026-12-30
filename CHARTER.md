# Steward charter and run record: Lean British Columbia Law

## The job

The British Columbia run of the provincial and territorial law
in Lean program, approved by Richardson Dec 8, 2026, with
Ontario first and Alberta second: build the British Columbia
repo to the same definition of complete as the federal repo
(lean-canadian-law), the Ontario repo (lean-ontario-law), and
the Alberta repo (lean-alberta-law), from British Columbia's
official source only, and push it as a public repo. On Dec 30,
2026, the project owner expanded this run to include the typed
Rules, Logic and Meaning layers for the 12 existing registered
BC source blocks. The expansion does not add source blocks or
extend the source beyond BC Laws. No outreach or promotion is
authorized by this charter.

## Scope

The structure layer, reference-proof layer and the owner-directed
Rules, Logic and Meaning layers for British Columbia law as
published by the King's Printer for British Columbia on BC Laws:

- every statute and regulation in the BC Laws public
  collection (the CiviX `statreg` index: the Acts in the A to Z
  listing and the regulations filed under each Act), in
  English (British Columbia publishes no parallel French law
  collection), as generated Lean values
- kernel-proved reference checks per instrument (internal,
  external, definition references). External references and
  defined-term uses are tagged in the CiviX XML (`bcl:link`,
  `in:term`); references to sections of the same instrument
  are not tagged and are extracted from the text by documented
  patterns, with the extraction precision measured on a
  hand-judged sample
- an executable check for duplicate designations
- for each registered block with accepted Text, typed rule
  contributions that cite only operative provisions in the
  accepted source scope, Logic proofs equivalent to those rules,
  and Meaning reports tied to the identified official version
- a generated results folder, a full build record, branding,
  README

Out of scope: the CiviX `psl` index (private, special and local
statutes, a separate collection from the public consolidated
statutes and regulations); the other provinces and territories
(each is its own Steward run).

The layer expansion is owner-attested at exact PR heads through
the central claim and regional-approval process. For this
owner-directed run, a separate local reviewer is waived; all
source, applicability, equivalence, and CI gates remain in force.

## Verification standard (adopted Dec 8, 2026)

Adopted from the program brief,
`~/workspace/provincial-law-lean-BRIEF.md`, on Richardson's
order of Dec 8, 2026. The brief's text is the canonical
wording for now; the federal CHARTER will carry the canonical
text once its fix unit lands. The standard, in substance:

1. The generator declares its modeling assumptions in
   writing: what a reference belongs to, how labels are
   compared, what each block type in the source means, what
   is excluded and why. For British Columbia that register
   is [MODEL.md](MODEL.md).
2. A golden corpus: a few instruments whose expected
   structure and references are written by hand from the raw
   official source by an agent who is not the generator,
   covering every block type the source has. The generator
   must reproduce them exactly, checked on every generator
   change. British Columbia's golden corpus is in `golden/`,
   checked by `tools/check-golden.py`.
3. A model audit role, separate from the verifier: it starts
   from the raw source and the statute text, reads the
   generator's rules, and hunts for classes of legal material
   the rules misread, sampling by anomaly (biggest clusters,
   strangest labels, most-faulted blocks).
4. Hard gate: this repo is not judged complete while a
   declared assumption is untested, a golden case fails, or
   a model-audit finding is open. Any item open at push time
   is written into the README limits.

British Columbia differences, noted explicitly as the
standard requires: the source is structured XML with tagged
external references and tagged defined terms, so the golden
corpus tests XML block parsing and the one extracted layer
(internal references) together; and the corpus is English
only, because British Columbia publishes no French
consolidation, so there is no divergence unit.

## Completion predicate

The run is done when all of these hold, checked by an
independent verifier and a judge in fresh context:

1. The generator covers every in-scope document the official
   collection serves, with part/schedule context in section
   identity. Exclusions are named, with the source-side
   reason.
2. Reference checks are proved in Lean per instrument, with
   an exact fault list per instrument. Kernel proofs and
   executable checks are never blurred, and the untagged-text
   extraction is labelled and measured wherever its numbers
   appear.
3. results/ holds the full generated fault lists, counts,
   and the precision measurement.
4. The library builds and every shard checks from a clean
   state: no sorry, no native_decide, no extra axioms.
5. Branding files exist under assets/ and the SVGs render.
6. README.md states the real generated counts, the method,
   the results with honest breakdowns, the build, the
   reproduction steps, the sources with dates and licence
   terms, and the limits.
7. The repo is pushed: remote HEAD equals local HEAD, and
   the GitHub page shows the README.
8. The verification standard's hard gate holds: every
   assumption in MODEL.md is tested by the golden corpus or
   the model audit or is named open in the README limits;
   every golden case passes; no model-audit finding is open.
9. The four federal lessons are each ruled on against the
   British Columbia source, in MODEL.md and by the model
   audit: block attribution, combined labels split or
   canonicalized before any comparison, table references
   classed separately from the start, and section identity.
   Until the audit reports per item and the golden corpus
   passes with those cases included, every count and fault
   list in this repo is PROVISIONAL.

## Unit record

Closed out Dec 9, 2026. Full record in VERIFICATION.md.

1. Coverage: PASS (judge, on the verifier's independent
   recount: 3,463 instruments, per-document agreement in
   every category).
2. Kernel-proved checks, layers never blurred: PASS.
3. results/ contents: PASS.
4. Build: PASS (37 of 37 shards, library builds, no
   sorry, no native_decide).
5. Branding: PASS.
6. README accuracy: PASS after correction (shard count
   36 corrected to 37; rule range corrected to A1 to A5,
   B1 to B8, T1 to T6; re-judged PASS).
7. Push: closed by the coordinator after the re-judge;
   remote HEAD verified equal to local HEAD by ls-remote
   (hash in the run report to the program coordinator;
   the pushed tree is this tree).
8. Hard gate: PASS after correction (the MA-3 limit and
   the precision residual classes added to the README
   limits; re-judged PASS). Golden corpus 4 of 4;
   model-audit findings MA-1 to MA-10 all dispositioned,
   none open.
9. Four federal lessons: PASS.
