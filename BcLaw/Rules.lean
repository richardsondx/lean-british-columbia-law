namespace BcLaw.Rules

structure Source where
  instrument : String
  context : String
  sectionId : String
  evidenceHash : String

structure Rule (Facts : Type) where
  source : Source
  applies : Facts → Prop
  exception : Facts → Prop
  outcome : Facts → Prop

def Rule.holds {Facts : Type} (r : Rule Facts) (x : Facts) : Prop :=
  r.applies x ∧ ¬ r.exception x → r.outcome x

def pilot : Source := ⟨"96103", "body", "1", "68a74a494dcfd43722fba8d406463d5694577b46d4059366d5050f7845e5a558"⟩
example : pilot.sectionId = "1" := rfl
end BcLaw.Rules
