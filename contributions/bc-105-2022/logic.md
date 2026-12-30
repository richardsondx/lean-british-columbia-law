# Accessible British Columbia Regulation · Logic

Represent the prescribed-organization relation as `Prescribed(org, date)`. For an organization in a Schedule row, the relation holds from its corresponding effective date. For each class in s. 3(b), it holds from 2023-09-01; for health authorities, from 2024-09-01. The Schedule row date and class rule are distinct evidence paths; class membership comes from the regulation's definitions and incorporated enactments. AccessAbility Week is a separate date predicate: `week.start = lastSundayOfMay(year)`.

Equivalence checks: a date before a row's effective date does not satisfy that row; the effective date itself does. Health authorities use the 2024 boundary even though the general s. 3(b) classes use 2023. The model says nothing about other Act obligations or a real entity's class when those facts are absent.

**Source anchor:** ss. 2–3 and Schedule; accepted Text SHA-256 `57621b2da831e1fcde1acaefe8a06009ca7f7234af226d8093b80789e2db8fde`.
