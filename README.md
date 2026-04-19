# Task Spec Linter

A zero-dependency Python linter for evaluating draft network task specifications before they are issued to contributors. Scores each draft against six quality rules, classifies it as APPROVE, REWRITE, or REJECT, and emits a deterministic JSON report with a prioritized rewrite queue.

## What It Does

- Evaluates 12 embedded sanitized draft task specs against six rules:
  - **Scope clarity** — detects vague language, insufficient deliverables, missing measurable acceptance criteria
  - **Network relevance** — checks alignment with core network topics, flags personal-goal drift and off-topic submissions
  - **Verification auditability** — scores verification type from code_submission (best) to none (worst)
  - **Duplicate risk** — Jaccard similarity against a registry of recently issued tasks
  - **Refusal ambiguity** — catches hedging language, weak criteria, and under-specified acceptance conditions
  - **Skill mismatch** — validates required skills against the available operator pool
- Classifies each draft as **APPROVE**, **REWRITE**, or **REJECT** with reason codes
- Outputs deterministic JSON with aggregate metrics and a prioritized rewrite queue ordered by network risk

## Output

The report includes:

| Field | Description |
|-------|-------------|
| `total_drafts` | Number of drafts evaluated |
| `decision_counts` | Breakdown of APPROVE / REWRITE / REJECT |
| `rule_hit_counts` | How often each reason code fired |
| `verification_type_counts` | Distribution of verification types across drafts |
| `duplication_risk_count` | Drafts flagged for duplicate overlap |
| `skill_mismatch_count` | Drafts with uncovered skill requirements |
| `prioritized_rewrite_queue` | REWRITE drafts sorted by highest network-risk first |

Plus a per-draft human-readable summary with decision, blocking reasons, and one concrete rewrite suggestion.

## Decision Logic

- **APPROVE** — all rules pass and weighted score >= 0.75
- **REJECT** — any rule fails with `severity: critical` (duplicate risk, skill mismatch, personal drift, off-topic, or hopelessly ambiguous with >2 weak criteria)
- **REWRITE** — non-critical rule failures that the task owner can repair before re-submission

## Reason Codes

| Code | Severity | Trigger |
|------|----------|---------|
| `VAGUE_SCOPE` | warning | Vague language, insufficient deliverables or criteria |
| `WEAK_VERIFICATION` | warning | Verification type is not objectively auditable |
| `AMBIGUOUS` | warning | Hedging language or weak acceptance criteria (1-2) |
| `HOPELESSLY_AMBIGUOUS` | critical | More than 2 weak acceptance criteria — unassignable |
| `DUPLICATE_RISK` | critical | High Jaccard similarity with a recently issued task |
| `SKILL_MISMATCH` | critical | No operator covers >= 50% of required skills |
| `PERSONAL_DRIFT` | critical | Personal-goal language detected |
| `OFF_TOPIC` | critical | No core network topics present |

## Fixture Coverage

The 12 embedded drafts cover every required case:

| Draft | Case Type | Expected Decision |
|-------|-----------|-------------------|
| draft-001 | Clean pass | APPROVE |
| draft-002 | Clean pass | APPROVE |
| draft-003 | Duplicate overlap with issued task | REJECT |
| draft-004 | Vague / research-only | REWRITE |
| draft-005 | Non-auditable verification (self_report) | REWRITE |
| draft-006 | Skill mismatch (rust, cryptography) | REJECT |
| draft-007 | Personal-goal drift | REJECT |
| draft-008 | No-response-prone ambiguity | REWRITE |
| draft-009 | Mixed vague + ambiguous | REWRITE |
| draft-010 | Borderline scope (peer_signoff) | REWRITE |
| draft-011 | Weak verification + vague | REWRITE |
| draft-012 | Off-topic scope drift | REJECT |

## Running

```bash
python3 task_spec_linter.py
```

No external dependencies. Requires Python 3.6+ (uses only `json`, `re`, `collections.Counter`).

## Example Output

```
========================================================================
PRE-ISSUANCE TASK SPEC LINTER — DETERMINISTIC REPORT
========================================================================

{
  "total_drafts": 12,
  "decision_counts": {"APPROVE": 2, "REJECT": 4, "REWRITE": 6},
  "rule_hit_counts": {
    "AMBIGUOUS": 2,
    "DUPLICATE_RISK": 1,
    "OFF_TOPIC": 1,
    "PERSONAL_DRIFT": 1,
    "SKILL_MISMATCH": 1,
    "VAGUE_SCOPE": 5,
    "WEAK_VERIFICATION": 4
  },
  ...
}

========================================================================
PER-DRAFT REVIEW SUMMARY
========================================================================

  [APPROVE] Build task spec validation endpoint
       ID: draft-001  |  Score: 0.9136
       Suggestion: No changes needed.

  [REJECT] Build contributor onboarding wizard
       ID: draft-003  |  Score: 0.832
       Blocking: DUPLICATE_RISK
       Suggestion: Substantially differentiate from 'Implement contributor
                   onboarding flow' or extend the existing task instead.
  ...
```

## Extending

- Add new rules: define a `rule_*(draft)` function returning `{rule, passed, score, severity, reason_code, issues, suggestion}`, then append it to the `RULES` list and add its weight to `WEIGHTS`.
- Adjust thresholds: modify the `passed` threshold in each rule or the `overall >= 0.75` gate in `lint_draft`.
- Add fixtures: append new draft dicts to `DRAFT_TASKS` following the existing schema.
- Add operators: append new skill-set entries to `OPERATOR_SKILLS`.
- Add recent tasks for duplicate detection: append to `RECENT_ISSUED_TASKS`.

## License

MIT
