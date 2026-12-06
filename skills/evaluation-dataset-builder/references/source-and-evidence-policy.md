# Source and Evidence Policy

## Source record

Each source has a unique `source_id` and a record with:

- type, from the `source_type` enum;
- title;
- version or `NOT PROVIDED`;
- effective date or `NOT PROVIDED`;
- owner or authority;
- locator;
- scope;
- quoted or paraphrased evidence.

Do not invent a version, clause, or date. Do not use one source ID for different documents.

## Evidence and conclusion

Separate observation from correct behavior:

- A trace shows what happened.
- An incident shows what was reported.
- User feedback shows what a user experienced.
- None of them alone proves the correct rule.

Use authoritative policy, current documentation, or a confirmed expert process for a high-confidence gold result. Use `needs_info` when the evidence is missing or conflicting.

## Source conflict

When sources conflict:

1. Apply an explicit priority rule, if one exists.
2. Apply scope and effective date. Do not choose a source only because it is newer.
3. If the conflict remains, keep both sources. Mark affected cases `needs_info`.
4. Record the source IDs, versions, clauses, scope, conflict, affected cases, owner, and next action.

## Synthetic and derived content

A derived scenario must state its basis and derivation. A synthetic case must use `case_origin=synthetic_gap_fill` and `source_type=synthetic_scenario`. Record its assumption, target gap, and verification need. Synthetic content cannot become `validated` or `approved` without independent evidence.

## Missing evidence

When evidence is missing, continue the work that does not depend on it. Mark affected cases and conclusions. Do not shrink the whole task. Do not turn a gap into a fact.
