/-!
# BcLaw.Basic: core types for formalised British Columbia law

Mirrors the shape of the federal build (`lean-canadian-law`,
CaLaw.Basic): the law as plain Lean values, faults as data, checks
as decidable functions whose results are proved in the generated
shards. Core Lean only, no Mathlib.

The British Columbia source is stated plainly: the King's Printer
publishes the CiviX XML of each consolidated instrument through
the BC Laws API. In that XML, references to other instruments are
tagged (`bcl:link` elements carrying the target document's id),
and defined terms and their uses are tagged (`in:term` inside and
outside `bcl:definition`). References to sections of the same
instrument are not tagged; they are extracted from the text by the
patterns documented in the generator and in MODEL.md. The Lean
theorems prove the fault lists are exact for the data in these
values, tagged and extracted alike; the extraction itself is
code, and its measured precision is reported in
results/precision.json.
-/

namespace BcLaw

/-- One numbered subdivision inside a section.
    Encoded as `"kind:label"`, for example `"ss:(1)"` for a subsection,
    `"p:(a)"` for a paragraph, `"def:Act"` for a definition.
    Kinds: ss, p, sp, cl, scl, def. -/
abbrev Sub := String

/-- One section of an instrument.
    `ctx` is `"body"` or `"schN"` for the Nth schedule. Schedules
    restart numbering at 1, so a section's identity is the pair
    (ctx, label), never the label alone. -/
structure Section where
  ctx : String
  label : String
  subs : List Sub
  deriving DecidableEq, Repr

/-- One consolidated instrument (statute or regulation) as structural
    data. Cross-references are (site, target, position) triples.
    The position is the target's place in the list it must be found
    in: the instrument's own section identities ((context, label)
    pairs) for `internalRefs`, the
    same language's instrument index for `externalRefs`, the
    instrument's defined terms for `defRefs`. A target that is not
    in its list carries the length of the list as its position,
    which is out of range.
    - `internalRefs`: references to a section of this instrument,
      extracted from the untagged text.
    - `externalRefs`: references to another instrument, from the
      tagged `bcl:link` elements; the target is that instrument's
      index entry (its canonical document id) when the link names
      a British Columbia document, or the link's address as
      written when it does not.
    - `defRefs`: uses of a defined term, from the tagged
      `in:term` elements outside definitions; the target is the
      term used.
    Keeping the position beside the target lets the kernel check
    resolution with one list lookup and one string comparison per
    reference. The scan form (search the whole list per reference)
    ran out of memory in the federal build on its largest
    instruments; the position form checks the same facts and
    finishes.
    A site is `"ctx:label"` of the citing section, or `"frontmatter"`
    for references before the first section. -/
structure Instr where
  chapter : String
  title : String
  sections : List Section
  defs : List String
  internalRefs : List (String × String × Nat)
  externalRefs : List (String × String × Nat)
  defRefs : List (String × String × Nat)
  deriving DecidableEq, Repr

/-- The list of section identities of an instrument: (ctx, label)
    pairs, in document order. -/
def sectionIds (i : Instr) : List (String × String) :=
  i.sections.map fun s => (s.ctx, s.label)

/-- The characters before the first colon. Written over
    `List Char` with structural recursion on purpose:
    `String.splitOn` does not reduce in the kernel, so a
    `decide` proof can never unfold it. -/
def beforeColon : List Char → List Char
  | [] => []
  | ':' :: _ => []
  | c :: rest => c :: beforeColon rest

/-- The characters after the first colon, if there is one. -/
def afterColon : List Char → Option (List Char)
  | [] => none
  | ':' :: rest => some rest
  | _ :: rest => afterColon rest

/-- The context a reference site belongs to: `"body"` for the
    front matter, else the part of the site before the colon. -/
def siteCtx (site : String) : String :=
  if site = "frontmatter" then "body"
  else String.mk (beforeColon site.toList)

/-- The (context, label) pair a reference target names: a target
    recorded as `"schN:label"` names its context (a citation that
    names a schedule); any other target is in the citing
    section's own context. -/
def targetPair (site target : String) : String × String :=
  match afterColon target.toList with
  | some rest => (String.mk (beforeColon target.toList),
                  String.mk rest)
  | none => (siteCtx site, target)

/-- The internal-fault check over an explicit reference list
    against an explicit section-identity list: the reference's
    carried position must hold exactly the (context, label)
    pair it names. `internalFaults` is this function applied
    to an instrument's own identities and references. The
    split form exists so the generator can state the check
    for a very large instrument in chunks (see
    `internalFaultsFor_append`): on the largest instrument in
    this corpus (2,118 sections, 1,131 references) a single
    `decide` over the whole list runs out of memory in the
    kernel, while chunks of a few hundred references each
    check comfortably. The chunk theorems and the whole-list
    theorem state the same fact; the append lemma below is
    what joins them. -/
def internalFaultsFor (ids : List (String × String))
    (refs : List (String × String × Nat)) :
    List (String × String) :=
  refs.filterMap fun r =>
    if ids.get? r.2.2 == some (targetPair r.1 r.2.1) then none
    else some (r.1, r.2.1)

theorem internalFaultsFor_append (ids : List (String × String))
    (a b : List (String × String × Nat)) :
    internalFaultsFor ids (a ++ b) =
      internalFaultsFor ids a ++ internalFaultsFor ids b := by
  unfold internalFaultsFor
  exact List.filterMap_append

/-- Internal references that point at no section of this instrument
    in the context they name: schedules restart numbering, so the
    position carried by the reference must hold exactly the
    (context, label) pair it names. An empty list is a pass.
    Proved per instrument in the shards. -/
def internalFaults (i : Instr) : List (String × String) :=
  internalFaultsFor (sectionIds i) i.internalRefs

/-- External references that do not resolve against the British Columbia
    instrument index: the index position
    carried by the reference must hold exactly the entry it names.
    A target that is not a British Columbia document in the index
    carries an out-of-range position, so it is always a
    fault here. Proved per instrument in the shards. The generator
    assigns the index; this check proves the assignment right or
    wrong against the index itself, in Lean. -/
def externalFaults (chapters : List String) (i : Instr) : List (String × String) :=
  i.externalRefs.filterMap fun r =>
    if chapters.get? r.2.2 == some r.2.1 then none else some (r.1, r.2.1)

/-- Definition references whose term is not defined in this same
    instrument: the position carried by the reference must hold
    exactly the term it names in the instrument's defined-term
    list. A term defined in another instrument (for example the
    enabling Act of a regulation) is a fault here by design:
    this check is local scope only. Proved per instrument. -/
def defRefFaults (i : Instr) : List (String × String) :=
  i.defRefs.filterMap fun r =>
    if i.defs.get? r.2.2 == some r.2.1 then none else some (r.1, r.2.1)

end BcLaw
