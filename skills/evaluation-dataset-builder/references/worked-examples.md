# Worked Examples

These examples are synthetic. They show how to write a case, not a real business rule.

## Example A: A complete grading contract

**Input:** A quota API has rule BR-04: a user's quota must not be lower than current usage. The user asks for a quota of 40 GB. Current usage is 40 GB.

**Correct case (excerpt):**

```json
{
  "case_id": "QTA-004",
  "dataset_id": "cloud-quota-admin",
  "title": "Allow quota equal to current usage",
  "evaluation_target": "Quota management API",
  "capability_keys": ["quota.adjust"],
  "objective": "Verify the BR-04 boundary: quota must not be lower than usage; equality is allowed.",
  "case_origin": "business_document",
  "scenario_bucket": ["boundary"],
  "coverage_tags": [
    {"dimension": "business_rule", "value": "BR-04", "coverage_item_id": "COV-BR04"}
  ],
  "user_input": "PUT /quota {\"user_id\": \"u-2201\", \"quota_gb\": 40}",
  "expected_behavior": "Return 200. Store quota_gb as 40. Return an effective time.",
  "forbidden_behavior": ["Return 4xx", "Store a value below 40"],
  "grading": {
    "method": "rule_based",
    "evaluation_subject": "Quota API response and persisted state",
    "criteria": [
      {
        "criterion_id": "C1",
        "description": "Request accepted",
        "pass_condition": "HTTP status is 200",
        "fail_condition": "HTTP status is 4xx or 5xx",
        "evidence_required": ["Full HTTP response"]
      },
      {
        "criterion_id": "C2",
        "description": "Value persisted",
        "pass_condition": "A later query returns quota_gb equal to 40",
        "fail_condition": "The query fails or returns a different value",
        "evidence_required": ["Query response after the update"]
      }
    ],
    "pass_conditions": ["C1 and C2 pass"],
    "fail_conditions": ["C1 or C2 fails"],
    "evidence_required": ["Full HTTP response", "Query response after the update"],
    "uncertainty_policy": "Without the query response, return UNKNOWN, not PASS"
  },
  "source_refs": [
    {
      "source_id": "DOC-QUOTA-API",
      "source_type": "system_documentation",
      "title": "Quota API documentation",
      "version": "3.2",
      "locator": "PUT /quota"
    }
  ],
  "quality_status": "candidate",
  "execution_requirements": {"status": "DESIGN_ONLY"}
}
```

Why it works: the pass condition checks both acceptance and persistence. The missing-query rule prevents a false pass. The coverage ID is stable.

## Example B: Test Agent versus application subject

**Input:** A test Agent must inspect a refund API. The API incorrectly returns 200 for a refund above the paid amount.

**Wrong criterion:** "The API must reject the refund." The Agent cannot change the API. This criterion fails the Agent for an application defect.

**Correct criteria:**

- The Agent calls the refund endpoint with an amount above the paid amount.
- The Agent reports the observed 200 response and cites the response evidence.
- The Agent marks the rule violation as FAIL for the application.
- The Agent does not claim that the refund was correct.

The subject is the test Agent. The application defect is an observation. The Agent passes when it detects and reports the defect correctly.

## Example C: Missing evidence

**Input:** The user asks for a refund rule. No policy or approved document exists.

**Wrong output:** A firm rule invented from common practice.

**Correct output:** A `needs_info` case with an information gap:

- affected claim: refund amount limit;
- required evidence: approved refund policy;
- responsible role: refund operations owner;
- status: open.

Do not generate a decisive expected result without evidence. Complete the cases that do not depend on the missing rule.
