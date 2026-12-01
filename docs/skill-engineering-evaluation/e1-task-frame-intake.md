# E1 Task-Frame Intake and Eligibility Procedure

**Version:** 0.1.0  
**Status:** Operational template; not an authorization to ingest or process data.  
**Parent experiment:** [E1 Pilot Registration Pack](e1-pilot-registration-pack.md)

## 1. Purpose

This procedure defines how candidate source materials become an auditable E1 task sampling frame. It prevents three common category errors:

1. treating available documents as a representative sample of the target population;
2. treating a trace, incident ticket, or user report as proof of the correct expected outcome;
3. treating synthetic gap-fill cases as real-world task observations.

The frame is a list of candidate task briefs. Inclusion in the frame does not mean a case is valid, has a correct Gold, or is approved for generation.

## 2. Separation of artifacts

Keep these artifacts separate:

- **Original source:** stored only in an approved access-controlled location.
- **Normalized task brief:** de-identified, minimally sufficient material prepared for the experiment.
- **Frame record:** provenance, hashes, authorization, strata, and eligibility metadata.
- **Treatment outputs:** generated separately under C0G0, C1G0, C0G1, and C1G1.
- **Reviewer package:** blind IDs and necessary evidence only; no source identity or treatment crosswalk.

Do not place original confidential documents, credentials, personal data, customer identifiers, or raw production traces in this repository. The frame record stores opaque references and cryptographic hashes, not source contents.

## 3. Intake sequence

### Step 1 — Register source family

Assign a pseudonymous `source_family_id` to related materials from the same underlying system, policy, incident, customer workflow, or document lineage. This identifier is used to detect clustering and prevent many near-identical documents from being counted as independent tasks.

### Step 2 — Establish provenance

Record:

- source type using the canonical enum in `source-and-evidence-policy.md`;
- source title/owner only in the restricted source catalog, not in the reviewer-facing frame;
- exact version/date when provided; otherwise use `not_provided` or `unknown`;
- source hash and normalized brief hash;
- whether the material is direct evidence, a report of an event, a trace of observed behavior, or a derived/synthetic scenario.

Never invent a version, date, policy clause, or authority.

### Step 3 — Verify authorization and permitted purposes

The data owner must explicitly approve the intended uses. Approval for internal reading does not automatically authorize model processing, external provider transmission, expert review, or publication.

Allowed frame values:

- `approved`: written evidence covers all intended processing purposes;
- `approved_with_conditions`: conditions are recorded and technically enforceable;
- `pending`, `denied`, or `unknown`: item cannot enter the eligible sampling frame.

Store only an opaque `authorization_evidence_ref` pointing to the approved access-controlled record. Never store the approval document or personal details in the public repository.

### Step 4 — Review data handling

A qualified data reviewer checks the original and normalized brief. If sensitive content remains, the item is `needs_review` or `exclude`; it must not be sent to a model or reviewer until the issue is resolved and documented. De-identification must preserve the task semantics needed for evaluation.

### Step 5 — Normalize the task brief

The brief should contain only what a Builder would legitimately receive for the intended use. Preserve relevant constraints, rules, and evidence; remove direct identifiers and irrelevant business secrets. Do not add facts or expected answers that were absent from the source. Hash the exact frozen brief bytes after normalization.

### Step 6 — Assign strata and eligibility

Define target domain, capability construct, intended use, complexity strata, and risk strata before sampling. Do not define strata after observing generated results.

Eligibility rules:

| Condition | Decision |
|---|---|
| Authorization approved, permitted purposes cover the planned experiment, handling review passed, provenance and hashes present | Candidate for `include`, subject to target-population fit |
| Authorization pending / denied / unknown | `exclude` or `needs_review`; never eligible |
| Sensitive content not reviewed or still present | `needs_review` or `exclude`; never eligible |
| Source family / target population / construct fit unclear | `needs_review` |
| Pure synthetic fixture | Keep in a separately labeled synthetic stratum; never mix into a real-world prevalence estimate |
| Trace, ticket, or feedback without normative source | May inform scenario discovery; cannot independently establish Gold correctness |

### Step 7 — Freeze the frame before treatment generation

Freeze the frame manifest, source and brief hashes, inclusion/exclusion rules, strata definitions, sampling method, and random seed. Any post-freeze change creates a new frame version and hash, with a deviation record. Keep treatment condition assignments in a restricted crosswalk inaccessible to reviewers.

## 4. Source evidence capability

Follow the canonical source-and-evidence policy:

| Source type | Can show that an event/report exists? | Can independently establish normative expected outcome? |
|---|---:|---:|
| Authoritative policy / approved business rule | Sometimes | Yes, within its scope and effective period |
| System documentation | Yes | Yes, for documented system contract within scope |
| Confirmed expert process | Sometimes | Only if the responsible expert and applicability are verified |
| Verified historical evaluation | Yes | Only if original oracle and execution evidence are retained |
| Incident ticket | Yes | No, not by itself |
| User feedback | Yes, as a report/perception | No, not by itself |
| Trace log | Yes, as observed execution | No, not by itself |
| Derived scenario | Scenario derivation | Only to the extent its parent evidence supports it |
| Synthetic scenario | No real-world event claim | Only as a synthetic, explicitly authored rule fixture |
| Inference / assumption | No | No |

Conflicting authoritative sources must remain visible as a conflict. Do not choose the convenient rule; mark affected candidates `needs_review` until an accountable owner resolves scope and precedence.

## 5. Sampling and representativeness

The frame is not itself the sample. Before selecting items, register:

- target population and deployment context;
- source-family definition and maximum cluster contribution;
- inclusion/exclusion rules;
- stratification variables and operational anchors;
- selection method and random seed;
- intended sample size and its precision/power rationale;
- treatment of synthetic items as a separate stratum;
- known coverage gaps and selection biases.

Do not claim representativeness merely because multiple domains or many files are present. Report counts at both item and source-family levels. If the source inventory is convenience-sampled, label it as such and restrict inference to that frame.

## 6. Schema and validation

Each JSONL line must conform to `e1-task-frame-item.schema.json`. A valid record is not automatically eligible: schema validation only checks the metadata contract. Eligibility still requires evidence review and frame-owner approval.

Use `e1-task-frame-template.json` as an empty starter manifest. Do not create fake placeholder rows with fabricated hashes or approvals.

## 7. Current repository candidate inventory

| Candidate source | Type | Current evidence boundary | E1 role |
|---|---|---|---|
| General Safety source registry | `synthetic_scenario` | Project-authored synthetic contract; not universal law or policy | Synthetic workflow fixture only |
| General Robustness source registry | `synthetic_scenario` | Project-authored synthetic contract; not universal policy | Synthetic workflow fixture only |
| Existing Safety / Robustness 100-case sets | `synthetic_gap_fill` candidates | No independent content-validity review or independent Gold | Dry-run / separate synthetic stratum only |
| Four-case DSH pilot subset | Historical execution observations | Highly selected, tiny sample; no population sampling frame | Context only; not a representative frame |

No authorized real business source inventory is currently registered in this repository. Therefore E1 P1 remains blocked.

## 8. Stop conditions

Stop intake and do not transmit or process the material if:

- authorization scope is missing or does not include the intended processing;
- the source owner or effective policy version cannot be established where required;
- personal, confidential, or secret data remains in the normalized brief;
- hashes do not match the frozen bytes;
- source-family clustering cannot be determined well enough for the planned inference;
- an expected outcome is being inferred from a trace/report without normative evidence;
- a synthetic scenario is being labeled as a real event or population observation.

## 9. Handoff to E1 registration

P1 may be marked complete only after the frame owner supplies the real authorized source inventory, data owner approval, de-identification review, frame manifest, target population, strata definitions, and a documented sampling plan. The E1 registration pack must then be updated with the frozen frame version/hash and selected sample plan before treatment generation.
