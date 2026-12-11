# Implementation Report Template

Written only by the `implementation-checker` agent. Fresh context — never the `clean-code` chat that produced the code.

```markdown
# Implementation report: [Feature / Product Name]

**Status:** PASS | FAIL
**Last updated:** [date]
**Sources:**
- Build package: [path]
- UX: [path]
- Architecture: [path]
- Files reviewed: [paths from implementer summary]

## Verdict

**PASS** if blocking = 0 **and** warnings = 0. Notes do not fail.

| Blocking | Warnings | Notes |
|----------|----------|-------|
| n | n | n |

## 1. Sound

Clean Code review of the changed files. Must-fix = Blocker. Should-fix = Warning. Nits = Note. Cite heuristic IDs (`G30`, `N1`, …) from `/Users/cgianelle/.cursor/agents/clean-code/smells.md`.

| ID | Severity | Owner | Finding | Resolution needed |
|----|----------|-------|---------|-------------------|
| S-1 | Blocker / Warning / Note | clean-code | | |

## 2. Spec met

P0/P1 FRs, UX states/flows, and binding ADs present in the change.

| ID | Source | Status | Gap |
|----|--------|--------|-----|
| FR-1 | build-package / ux / AD-n | met / missing / partial | |

## 3. Tests and coverage

- Test command: [command run]
- Result: pass / fail / could-not-run
- New/changed code covered: yes / no / unknown

Fail closed if tests cannot be run (Blocker). Fail if any test failed (Blocker). New/changed code without coverage is a Blocker when a coverage tool exists; otherwise a Warning unless no test exercises the new behavior (then Blocker).

| ID | Severity | Finding | Resolution needed |
|----|----------|---------|-------------------|
| T-1 | | | |

## Issues

### Blockers

| ID | Owner | Resolution needed |
|----|-------|-------------------|
| B-1 | clean-code | |

### Warnings

| ID | Owner | Resolution needed |
|----|-------|-------------------|
| W-1 | clean-code | |

### Notes

1. ...
```

## Writing guidance

- Read only the paths in the prompt. Do not edit application code or specs.
- Owner for implementation findings is `clean-code` unless a gap requires a spec change (`product-manager` / `ux-designer` / `architect`) — those are Blockers that the parent must stop on, not send back to `clean-code`.
- Do not invent coverage numbers. Report what the tool printed, or that no tool exists.
