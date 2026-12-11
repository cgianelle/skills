# Mutation Report Template

Written only by the `mutation-analyzer` agent. Fill every section; write "none" rather than deleting one.

```markdown
# Mutation report: [scope — feature / branch / repo]

**Status:** PASS | FAIL
**Date:** [YYYY-MM-DD]
**Scope:** [--diff main | --feature <slug> | paths | --repo (sampled)]
**Files mutated:** [paths]
**Engine:** [tool name + version | agent-crafted]
**Test command:** [command]
**Baseline:** green | red | could-not-run — [wall time]
**Spec used for MO-SP:** [path | none]

## Score

**Score = killed ÷ (total − equivalent)**

| Total | Killed | Survived | No coverage | Timeout | Equivalent | Score |
|-------|--------|----------|-------------|---------|------------|-------|
| n | n | n | n | n | n | n% |

| Blocking | Warnings | Notes |
|----------|----------|-------|
| n | n | n |

PASS only if blocking = 0 **and** warnings = 0.

## Mutants

| ID | Location | Operator | Change | Status | Killed by / why it lived |
|----|----------|----------|--------|--------|--------------------------|
| M-1 | `src/x.ts:42` | MO-RL | `total >= 100` → `total > 100` | KILLED / SURVIVED / NO-COVERAGE / TIMEOUT / EQUIVALENT | `test name` / reason |

## Findings

Group survivors that one test would kill. Owner is always `clean-code`.

| ID | Severity | Mutants | Owner | Gap | Resolution needed |
|----|----------|---------|-------|-----|-------------------|
| MUT-1 | Blocker / Warning | M-3, M-4 | clean-code | [what the tests don't pin down] | [what a new/stronger test must assert, with the input to use] |

## Notes

1. Equivalent mutants and their reasons.
2. Timeouts.
3. Sampling limits (what was not mutated and why).
```

## Writing guidance

- Do not invent numbers. Report what the tool printed or what the runs produced.
- A red or unrunnable baseline is a single Blocker (`MUT-0`, Owner `clean-code`); leave the score and mutant tables empty.
- Resolution needed describes the **test**, never a production-code change.
