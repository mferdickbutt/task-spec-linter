import json
import re
from collections import Counter

RECENT_ISSUED_TASKS = [
    {
        "title": "Implement contributor onboarding flow",
        "description": (
            "Build a step-by-step onboarding wizard for new network contributors "
            "including skill assessment, task preference selection, and initial "
            "task assignment."
        ),
    },
    {
        "title": "Design task routing algorithm v2",
        "description": (
            "Create an improved task routing algorithm that considers contributor "
            "skill profiles, task complexity, and network load balancing."
        ),
    },
    {
        "title": "Add verification checklist to task specs",
        "description": (
            "Extend the task specification schema to include a structured "
            "verification checklist with pass/fail criteria for each deliverable."
        ),
    },
]

OPERATOR_SKILLS = [
    {"id": "op-1", "skills": {"python", "backend", "api-design", "database", "testing"}},
    {"id": "op-2", "skills": {"frontend", "react", "ui-design", "css", "accessibility"}},
    {"id": "op-3", "skills": {"devops", "docker", "kubernetes", "ci-cd", "monitoring"}},
    {"id": "op-4", "skills": {"python", "data-analysis", "ml", "statistics", "visualization", "research"}},
    {"id": "op-5", "skills": {"security", "audit", "compliance", "encryption", "authentication"}},
]

VAGUE_TERMS = {
    "explore", "investigate", "look into", "consider", "maybe",
    "possibly", "perhaps", "think about", "brainstorm", "ideate",
    "research", "figure out", "understand", "learn about",
}

AMBIGUITY_SIGNALS = {
    "or something", "etc", "and so on", "whatever", "some kind",
    "not sure", "tbd", "to be determined", "up to you",
}

PERSONAL_DRIFT_TERMS = {
    "my project", "my portfolio", "i want", "i need", "my career",
    "personal project", "my own", "for my", "help me learn",
    "my resume", "my github", "my learning",
}

NETWORK_CORE_TOPICS = {
    "task", "contributor", "contributor", "routing", "issuance",
    "verification", "network", "spec", "linter", "quality",
    "audit", "integrity", "beta", "operator", "draft", "queue",
    "assignment", "skill", "onboarding", "scoring", "pipeline",
    "dashboard", "monitoring", "lint", "validate", "checklist",
}

VERIFICATION_SCORES = {
    "code_submission": 1.0,
    "document_review": 0.7,
    "peer_signoff": 0.5,
    "self_report": 0.2,
    "none": 0.0,
}

DRAFT_TASKS = [
    {
        "id": "draft-001",
        "title": "Build task spec validation endpoint",
        "description": (
            "Implement a REST endpoint that accepts a draft task spec JSON "
            "payload and returns a validation report with pass/fail status for "
            "each required field, including title uniqueness check against the "
            "existing task database."
        ),
        "skills_required": ["python", "api-design", "testing"],
        "verification_type": "code_submission",
        "deliverables": [
            "API endpoint source code",
            "Unit tests with 90%+ coverage",
            "OpenAPI spec update",
        ],
        "acceptance_criteria": [
            "Endpoint returns 200 with validation report for valid specs",
            "Endpoint returns 422 with field-level error messages for invalid specs",
            "All existing tests pass",
        ],
        "estimated_complexity": "medium",
        "tags": ["backend", "validation", "api"],
    },
    {
        "id": "draft-002",
        "title": "Create contributor skill profile schema",
        "description": (
            "Design and implement a database schema for contributor skill "
            "profiles that supports hierarchical skill categories, self-assessed "
            "proficiency levels, and peer-verified endorsements with timestamps."
        ),
        "skills_required": ["database", "python", "api-design"],
        "verification_type": "code_submission",
        "deliverables": [
            "Migration script",
            "Schema documentation",
            "Seed data script for testing",
        ],
        "acceptance_criteria": [
            "Schema supports at least 3 levels of skill hierarchy",
            "Migration runs cleanly on test database",
            "Seed data loads without errors",
        ],
        "estimated_complexity": "medium",
        "tags": ["database", "schema", "contributors"],
    },
    {
        "id": "draft-003",
        "title": "Build contributor onboarding wizard",
        "description": (
            "Build a step-by-step onboarding wizard for new network "
            "contributors including skill assessment, task preference selection, "
            "and initial task assignment flow with progress tracking."
        ),
        "skills_required": ["frontend", "react", "ui-design"],
        "verification_type": "code_submission",
        "deliverables": [
            "Wizard component",
            "Integration tests",
        ],
        "acceptance_criteria": [
            "Wizard completes in under 5 minutes for test users",
            "Skill assessment results stored correctly",
        ],
        "estimated_complexity": "high",
        "tags": ["frontend", "onboarding", "contributors"],
    },
    {
        "id": "draft-004",
        "title": "Explore modern routing strategies",
        "description": (
            "Research and explore modern task routing strategies including "
            "ML-based approaches, graph-based algorithms, and hybrid methods. "
            "Look into how other platforms handle contributor-task matching and "
            "consider which approaches might work for our network."
        ),
        "skills_required": ["research", "data-analysis"],
        "verification_type": "document_review",
        "deliverables": [
            "Research document",
        ],
        "acceptance_criteria": [
            "Document covers at least 3 routing approaches",
        ],
        "estimated_complexity": "medium",
        "tags": ["research", "routing"],
    },
    {
        "id": "draft-005",
        "title": "Improve task queue throughput",
        "description": (
            "Optimize the task queue processing pipeline to increase throughput "
            "by at least 40% through batch processing, priority scheduling, and "
            "parallel execution of independent tasks."
        ),
        "skills_required": ["python", "backend", "database"],
        "verification_type": "self_report",
        "deliverables": [
            "Optimized queue processor",
            "Performance benchmarks",
        ],
        "acceptance_criteria": [
            "Queue throughput increases by 40% under standard load",
            "No task ordering violations for priority tasks",
        ],
        "estimated_complexity": "high",
        "tags": ["backend", "performance", "queue"],
    },
    {
        "id": "draft-006",
        "title": "Implement end-to-end encryption for task data",
        "description": (
            "Design and implement AES-256 encryption for all task specification "
            "data at rest and in transit, including key management, rotation "
            "policies, and compliance documentation for the security audit."
        ),
        "skills_required": ["rust", "cryptography", "compliance", "security-audit"],
        "verification_type": "code_submission",
        "deliverables": [
            "Encryption module",
            "Key management service",
            "Compliance report",
        ],
        "acceptance_criteria": [
            "All task data encrypted at rest",
            "Key rotation completes without downtime",
            "Passes security audit checklist",
        ],
        "estimated_complexity": "high",
        "tags": ["security", "encryption", "compliance"],
    },
    {
        "id": "draft-007",
        "title": "Build my personal task management dashboard",
        "description": (
            "I want to build a personal dashboard for my project that tracks my "
            "tasks, my contributions, and my learning progress. This will help "
            "me build my portfolio and improve my resume while contributing to "
            "the network."
        ),
        "skills_required": ["frontend", "react"],
        "verification_type": "code_submission",
        "deliverables": [
            "Dashboard application",
        ],
        "acceptance_criteria": [
            "Dashboard displays personal task history",
        ],
        "estimated_complexity": "medium",
        "tags": ["personal", "dashboard"],
    },
    {
        "id": "draft-008",
        "title": "Fix various issues in task routing",
        "description": (
            "Fix some issues with the task routing system. There are bugs and "
            "performance problems etc. The routing might be slow or maybe it "
            "assigns tasks incorrectly sometimes. Not sure exactly what is wrong "
            "but it needs to be fixed somehow."
        ),
        "skills_required": ["python", "backend"],
        "verification_type": "peer_signoff",
        "deliverables": [
            "Bug fixes",
        ],
        "acceptance_criteria": [
            "Fix whatever is broken",
            "Make it work better",
        ],
        "estimated_complexity": "low",
        "tags": ["maintenance", "routing", "bugs"],
    },
    {
        "id": "draft-009",
        "title": "Improve network contributor experience",
        "description": (
            "Think about ways to improve the contributor experience on the "
            "network. Consider new features and brainstorm improvements to the "
            "task flow, etc. The goal is to make contributors happier and more "
            "productive."
        ),
        "skills_required": ["ui-design", "frontend"],
        "verification_type": "document_review",
        "deliverables": [
            "Experience improvement proposals",
        ],
        "acceptance_criteria": [
            "At least some improvements proposed",
        ],
        "estimated_complexity": "low",
        "tags": ["ux", "contributors"],
    },
    {
        "id": "draft-010",
        "title": "Add monitoring dashboards for task pipeline",
        "description": (
            "Set up Grafana dashboards to monitor the task issuance pipeline "
            "including queue depth, processing latency, error rates, and "
            "contributor assignment metrics. Use existing Prometheus metrics."
        ),
        "skills_required": ["devops", "monitoring", "docker"],
        "verification_type": "peer_signoff",
        "deliverables": [
            "Grafana dashboard JSON configs",
            "Documentation",
        ],
        "acceptance_criteria": [
            "Dashboard shows real-time queue depth",
            "Alerts configured for error rate thresholds",
        ],
        "estimated_complexity": "medium",
        "tags": ["devops", "monitoring", "observability"],
    },
    {
        "id": "draft-011",
        "title": "Investigate task completion bottlenecks",
        "description": (
            "Investigate why some tasks take longer than expected to complete. "
            "Look into potential causes like unclear specs, skill mismatches, or "
            "routing inefficiencies. Figure out what the main bottleneck is."
        ),
        "skills_required": ["data-analysis", "python"],
        "verification_type": "none",
        "deliverables": [
            "Analysis report",
        ],
        "acceptance_criteria": [
            "Report identifies at least one bottleneck",
        ],
        "estimated_complexity": "medium",
        "tags": ["analysis", "task-quality"],
    },
    {
        "id": "draft-012",
        "title": "Create cryptocurrency trading bot",
        "description": (
            "Build an automated cryptocurrency trading bot that uses technical "
            "analysis indicators to execute trades on major exchanges. Include "
            "backtesting framework and risk management module."
        ),
        "skills_required": ["python", "ml", "api-design"],
        "verification_type": "code_submission",
        "deliverables": [
            "Trading bot source code",
            "Backtesting results",
            "API integration",
        ],
        "acceptance_criteria": [
            "Bot executes trades based on configured strategies",
            "Backtesting covers at least 6 months of historical data",
        ],
        "estimated_complexity": "high",
        "tags": ["crypto", "trading", "automation"],
    },
]


def tokenize(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def jaccard(text_a, text_b):
    a = set(tokenize(text_a))
    b = set(tokenize(text_b))
    union = a | b
    if not union:
        return 0.0
    return len(a & b) / len(union)


def _text_of(draft):
    return draft["title"] + " " + draft["description"]


def rule_scope_clarity(draft):
    text = _text_of(draft).lower()
    hits = sorted(t for t in VAGUE_TERMS if t in text)
    num_deliverables = len(draft.get("deliverables", []))
    num_criteria = len(draft.get("acceptance_criteria", []))
    has_measurable = any(
        any(ch.isdigit() for ch in c)
        for c in draft.get("acceptance_criteria", [])
    )
    score = 1.0
    issues = []
    if hits:
        score -= 0.25 * len(hits)
        issues.append("Vague language: " + ", ".join(hits))
    if num_deliverables < 2:
        score -= 0.2
        issues.append("Fewer than 2 deliverables")
    if num_criteria < 2:
        score -= 0.2
        issues.append("Fewer than 2 acceptance criteria")
    if not has_measurable:
        score -= 0.1
        issues.append("No measurable acceptance criteria")
    score = max(0.0, score)
    passed = score >= 0.7
    return {
        "rule": "scope_clarity",
        "passed": passed,
        "score": round(score, 4),
        "severity": "warning",
        "reason_code": None if passed else "VAGUE_SCOPE",
        "issues": issues,
        "suggestion": (
            "Replace vague terms with concrete deliverables and add "
            "measurable acceptance criteria."
            if not passed
            else ""
        ),
    }


def rule_network_relevance(draft):
    text = _text_of(draft)
    tokens = set(tokenize(text))
    core_hits = tokens & NETWORK_CORE_TOPICS
    personal_hits = [t for t in PERSONAL_DRIFT_TERMS if t in text.lower()]
    score = 1.0
    issues = []
    severity = "warning"
    if core_hits:
        score = min(1.0, 0.4 + 0.15 * len(core_hits))
    else:
        score = 0.1
        issues.append("No core network topics found")
    if personal_hits:
        score *= 0.15
        issues.append("Personal-goal drift: " + ", ".join(personal_hits[:3]))
        severity = "critical"
    score = round(max(0.0, min(1.0, score)), 4)
    if score < 0.3 and not personal_hits:
        severity = "critical"
        issues.append("Topic is outside network scope")
    passed = score >= 0.5
    return {
        "rule": "network_relevance",
        "passed": passed,
        "score": score,
        "severity": severity,
        "reason_code": (
            None
            if passed
            else ("PERSONAL_DRIFT" if personal_hits else "OFF_TOPIC")
        ),
        "issues": issues,
        "suggestion": (
            "Reframe around network goals, not personal objectives."
            if personal_hits
            else (
                "Align the draft with core network topics: task issuance, "
                "contributor management, routing, or verification."
                if score < 0.5
                else ""
            )
        ),
    }


def rule_verification_auditability(draft):
    vtype = draft.get("verification_type", "none")
    score = VERIFICATION_SCORES.get(vtype, 0.0)
    passed = score >= 0.6
    issues = []
    if not passed:
        issues.append(f"Verification type '{vtype}' is not objectively auditable")
    return {
        "rule": "verification_auditability",
        "passed": passed,
        "score": round(score, 4),
        "severity": "warning",
        "reason_code": None if passed else "WEAK_VERIFICATION",
        "issues": issues,
        "suggestion": (
            "Change verification type to code_submission or document_review "
            "with concrete pass/fail criteria."
            if not passed
            else ""
        ),
    }


def rule_duplicate_risk(draft):
    draft_text = _text_of(draft)
    best_score = 0.0
    best_match = None
    for recent in RECENT_ISSUED_TASKS:
        recent_text = recent["title"] + " " + recent["description"]
        sim = jaccard(draft_text, recent_text)
        if sim > best_score:
            best_score = sim
            best_match = recent["title"]
    score = round(max(0.0, 1.0 - best_score), 4)
    passed = best_score < 0.40
    issues = []
    if best_score >= 0.30:
        issues.append(
            f"Similarity {best_score:.0%} with issued task: {best_match}"
        )
    return {
        "rule": "duplicate_risk",
        "passed": passed,
        "score": score,
        "severity": "critical",
        "reason_code": None if passed else "DUPLICATE_RISK",
        "issues": issues,
        "suggestion": (
            f"Substantially differentiate from '{best_match}' or extend "
            "the existing task instead."
            if not passed
            else ""
        ),
    }


def rule_refusal_ambiguity(draft):
    text = _text_of(draft).lower()
    hits = sorted(s for s in AMBIGUITY_SIGNALS if s in text)
    criteria = draft.get("acceptance_criteria", [])
    weak_criteria = sum(
        1
        for c in criteria
        if len(c.split()) < 5 or any(w in c.lower() for w in ("whatever", "somehow", "better"))
    )
    hopeless = weak_criteria > 2
    score = 1.0
    issues = []
    if hits:
        score -= 0.3 * len(hits)
        issues.append("Ambiguous phrasing: " + ", ".join(hits))
    if weak_criteria:
        score -= 0.2 * weak_criteria
        issues.append(f"{weak_criteria} weak acceptance criteria")
    if len(criteria) < 2:
        score -= 0.2
        issues.append("Fewer than 2 acceptance criteria")
    score = max(0.0, score)
    passed = score >= 0.7
    severity = "critical" if hopeless else "warning"
    reason_code = None
    if not passed:
        reason_code = "HOPELESSLY_AMBIGUOUS" if hopeless else "AMBIGUOUS"
    return {
        "rule": "refusal_ambiguity",
        "passed": passed,
        "score": round(score, 4),
        "severity": severity,
        "reason_code": reason_code,
        "issues": issues,
        "suggestion": (
            "Draft has more than 2 weak acceptance criteria and cannot be "
            "reliably assigned — rewrite all criteria with specific, measurable "
            "outcomes before re-submitting."
            if hopeless
            else (
                "Replace hedging language, write specific acceptance criteria "
                "with measurable outcomes."
                if not passed
                else ""
            )
        ),
    }


def rule_skill_mismatch(draft):
    required = set(draft.get("skills_required", []))
    if not required:
        return {
            "rule": "skill_mismatch",
            "passed": True,
            "score": 1.0,
            "severity": "critical",
            "reason_code": None,
            "issues": [],
            "suggestion": "",
        }
    best_overlap = 0.0
    best_op_id = OPERATOR_SKILLS[0]["id"]
    best_op_skills = OPERATOR_SKILLS[0]["skills"]
    for op in OPERATOR_SKILLS:
        overlap = len(required & op["skills"]) / len(required)
        if overlap > best_overlap:
            best_overlap = overlap
            best_op_id = op["id"]
            best_op_skills = op["skills"]
    passed = best_overlap >= 0.5
    score = round(best_overlap, 4)
    issues = []
    if not passed:
        missing = sorted(required - best_op_skills)
        issues.append(
            f"Best operator {best_op_id} covers only {best_overlap:.0%} of "
            f"required skills. Uncovered: {', '.join(missing)}"
        )
    return {
        "rule": "skill_mismatch",
        "passed": passed,
        "score": score,
        "severity": "critical",
        "reason_code": None if passed else "SKILL_MISMATCH",
        "issues": issues,
        "suggestion": (
            "Restrict required skills to the available operator pool "
            "(python, frontend, devops, data-analysis, security) or "
            "recruit operators with the missing skills first."
            if not passed
            else ""
        ),
    }


RULES = [
    ("scope_clarity", rule_scope_clarity),
    ("network_relevance", rule_network_relevance),
    ("verification_auditability", rule_verification_auditability),
    ("duplicate_risk", rule_duplicate_risk),
    ("refusal_ambiguity", rule_refusal_ambiguity),
    ("skill_mismatch", rule_skill_mismatch),
]

WEIGHTS = {
    "scope_clarity": 0.20,
    "network_relevance": 0.20,
    "verification_auditability": 0.15,
    "duplicate_risk": 0.20,
    "refusal_ambiguity": 0.10,
    "skill_mismatch": 0.15,
}


def lint_draft(draft):
    results = []
    for name, fn in RULES:
        results.append(fn(draft))
    overall = sum(WEIGHTS[r["rule"]] * r["score"] for r in results)
    has_critical = any(not r["passed"] and r["severity"] == "critical" for r in results)
    all_pass = all(r["passed"] for r in results)
    if all_pass and overall >= 0.75:
        decision = "APPROVE"
    elif has_critical:
        decision = "REJECT"
    else:
        decision = "REWRITE"
    blocking = [r["reason_code"] for r in results if not r["passed"] and r["reason_code"]]
    suggestions = [r["suggestion"] for r in results if not r["passed"] and r["suggestion"]]
    return {
        "id": draft["id"],
        "title": draft["title"],
        "decision": decision,
        "overall_score": round(overall, 4),
        "rule_results": results,
        "blocking_reasons": blocking,
        "suggestion": suggestions[0] if suggestions else "No changes needed.",
    }


def main():
    linted = [lint_draft(d) for d in DRAFT_TASKS]
    decision_counts = Counter(d["decision"] for d in linted)
    rule_hit_counts = Counter()
    for d in linted:
        for r in d["rule_results"]:
            if not r["passed"] and r["reason_code"]:
                rule_hit_counts[r["reason_code"]] += 1
    verification_counts = Counter(d.get("verification_type", "unknown") for d in DRAFT_TASKS)
    dup_count = sum(
        1
        for d in linted
        if any(r["rule"] == "duplicate_risk" and not r["passed"] for r in d["rule_results"])
    )
    skill_count = sum(
        1
        for d in linted
        if any(r["rule"] == "skill_mismatch" and not r["passed"] for r in d["rule_results"])
    )
    rewrite_queue = sorted(
        (d for d in linted if d["decision"] == "REWRITE"),
        key=lambda d: d["overall_score"],
    )
    queue_out = [
        {
            "id": d["id"],
            "title": d["title"],
            "risk_score": round(1.0 - d["overall_score"], 4),
            "blocking_reasons": d["blocking_reasons"],
        }
        for d in rewrite_queue
    ]
    report = {
        "total_drafts": len(DRAFT_TASKS),
        "decision_counts": dict(sorted(decision_counts.items())),
        "rule_hit_counts": dict(sorted(rule_hit_counts.items())),
        "verification_type_counts": dict(sorted(verification_counts.items())),
        "duplication_risk_count": dup_count,
        "skill_mismatch_count": skill_count,
        "prioritized_rewrite_queue": queue_out,
    }
    print("=" * 72)
    print("PRE-ISSUANCE TASK SPEC LINTER — DETERMINISTIC REPORT")
    print("=" * 72)
    print()
    print(json.dumps(report, indent=2))
    print()
    print("=" * 72)
    print("PER-DRAFT REVIEW SUMMARY")
    print("=" * 72)
    for d in linted:
        print()
        print(f"  [{d['decision']}] {d['title']}")
        print(f"       ID: {d['id']}  |  Score: {d['overall_score']}")
        if d["blocking_reasons"]:
            print(f"       Blocking: {', '.join(d['blocking_reasons'])}")
        print(f"       Suggestion: {d['suggestion']}")
    print()
    print("=" * 72)
    print("QUEUE — PRIORITIZED REWRITES (highest network-risk first)")
    print("=" * 72)
    for entry in queue_out:
        print(
            f"  {entry['id']}  risk={entry['risk_score']:.2f}  "
            f"reasons={entry['blocking_reasons']}"
        )
        print(f"    {entry['title']}")
    print()


if __name__ == "__main__":
    main()
