# Coverage Design

## Define the universe first

Define a finite coverage universe before generating cases. Each item has:

- a stable `coverage_item_id`;
- a dimension and value;
- applicability;
- a source or business reason;
- a risk level;
- a coverage status;
- an uncovered reason, when no case covers it.

Use dimensions that fit the target: capability, business rule, workflow state, role, input condition, risk, tool, environment, or source type. Record why a dimension is not applicable.

## Build from the business model

Model actors, capabilities, entities, states, rules, workflows, operations, constraints, risks, failure modes, and observable evidence. If the evidence is thin, use a smaller model. Do not invent entities or rules.

## Generate from gaps

Order gaps by business impact, known incidents, capability uncertainty, diagnostic value, and cost. Each new case must state which gap it fills and what coverage value it adds. Do not generate a Cartesian product of dimensions. Do not add cases that differ only in wording.

## Measure coverage

Coverage rate is:

`covered applicable items / applicable items`

Report the numerator, denominator, uncovered items, and counting rule. A case with several tags counts once in the case count, and once for each applicable coverage item. A denominator of zero is `NOT_APPLICABLE`, not 0 percent.

Do not count `needs_info` items as covered. Do not count a positive control as evidence of discrimination. Keep positive controls in a separate bucket.

## Coverage check

- Every coverage item has a stable ID.
- Every case tag resolves to one item.
- Every item's case set is consistent with the case tags.
- Uncovered items have a reason.
- The matrix can be regenerated from the cases.
- The summary totals match the items.
