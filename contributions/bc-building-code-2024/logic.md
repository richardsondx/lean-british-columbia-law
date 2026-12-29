# British Columbia Building Code 2024 · Logic

`VancouverReview.lean` models the route and published date cutoffs independently: provincial general commencement (2024-03-08), provincial legacy seismic/adaptability transition (before 2025-03-10), Vancouver VBBL commencement (2025-09-15), Vancouver ordinary seismic transition (permit submitted before 2026-09-15), and the possible in-stream CBO deferral through 2027-03-08.

The deferral function requires two externally established facts: an in-stream project and CBO acceptance. It therefore cannot return the deferral merely because the permit date is before its deadline. The route function returns Vancouver bylaw versus provincial assessment; it is not a complete jurisdictional or technical-compliance solver.

**Source anchors:** Building Act ss. 2–5; BCBC 2024; B24-10-R2; VBBL 14343, Division C, s. 3.3 and the City adoption page. These definitions model only the transition subset listed above. They do not certify complete NBC/BCBC Parts 3 and 9 equivalence or all code amendments.
