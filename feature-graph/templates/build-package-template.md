# Build Package Template

Implementer-facing merge of PRD + UX + architecture. Write this file **only on PASS** (zero blockers). Do not write it on FAIL.

```markdown
# Build package: [Feature / Product Name]

**Status:** Ready for implementation
**Last updated:** [date]
**Check report:** [path to check-report.md]
**Sources:**
- PRD: [path]
- Routing: [path] — Final `ux=… arch=… fast=…`
- UX: [path] | Not applicable: ux-designer skipped per routing.md
- Architecture: [path] | Not applicable: architect skipped per routing.md
- Reconciliation: [path] | n/a

## 1. Outcome

What success looks like (from PRD goals). One short paragraph.

## 2. Build these requirements

P0 first, then P1. Omit P2 unless the PRD marked them in MVP.

| ID | Requirement | UX screens / flows | ADs that bind it |
|----|-------------|--------------------|------------------|
| FR-1 | | | AD-n |

## 3. Experience to implement

*If UX was skipped:* write "Not applicable: ux-designer skipped per routing.md." and stop the section. Do not design anything here.

Summary of the UX direction, key flow, and screen list. Point to `ux.md` for full specs; do not rewrite the UX doc.

- Happy path:
- Critical states (empty / loading / error / success):
- Accessibility commitments:

## 4. Architecture to follow

*If architecture was skipped:* write "Not applicable: architect skipped per routing.md. Follow the existing structure and patterns of the code being changed." Keep only the ubiquitous language table, taken from the PRD's own terms. No ADs.

Summary of paradigm, structural seed, and binding ADs. Point to `architecture.md` for full decisions; do not rewrite ADs. Copy the ubiquitous language table from architecture; do not invent terms.

- Paradigm:
- Structural seed:
- Binding ADs (ID + Rule):
- Stack pins:
- Owning bounded context(s):
- Ubiquitous language:

| Term | Meaning in this system | Do not call it |
|------|------------------------|----------------|
| … | … | … |

## 5. Non-functional constraints

Measurable NFRs the implementation must honor.

## 6. Out of scope

From the PRD. Do not implement these.

## 7. Do not invent

Open questions and `[ASSUMPTION]` items. If blocked, stop and ask — do not fill gaps silently.

- **Open:** ...
- **Assumed (treat as given unless contradicted by code):** ...

## 8. Suggested implementation order

Smallest vertical slice that delivers P0 value, then the rest.

1. ...
```

## Writing guidance

- Merge, don't originate. Every requirement, screen, and AD must trace to a source doc.
- **Slim package (PRD-only / fast path):** sections 1, 2 (drop the UX and AD columns), 5, 6, 7, 8 only.
- Keep this shorter than the sources combined. The developer reads this first, then opens the source files as needed.
- If you are tempted to resolve a conflict here, that is a checker FAIL — go back to the report instead.
