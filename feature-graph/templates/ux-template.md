# UX Spec Template

Use this structure for graph runs (PRD in → UX spec out). Omit sections that are genuinely irrelevant. For standalone UX work, use the same skeleton or a smaller subset (direction-only, critique-only, one screen).

```markdown
# UX: [Feature / Product Name]

**Status:** Draft | In Review | Approved
**Author:** Sally
**Last updated:** [date]
**Sources:** [path to prd.md]

## 1. Goal

[Primary user and the outcome this experience must deliver.]

## 2. Recommended direction

[The design and why. One strong direction. Alternatives only if they are real choices.]

## 3. PRD review (UX lens)

Issues found in the PRD. Do not silently rewrite product scope.

| ID | Severity | Finding | Suggested change |
|----|----------|---------|------------------|
| | Critical / High / Medium / Low | | |

## 4. Users and jobs

- **Primary:** [who] — [job to be done]
- **Secondary:** [who] — [job to be done]
- Context, constraints, and existing product patterns reused

## 5. Key flow

Happy path, then recovery paths. Compact Mermaid only when branching is easier as a diagram than as a list.

1. ...

## 6. Information architecture and navigation

Hierarchy, entry points, and where this sits in the product.

## 7. Screen inventory

| Screen | Purpose | Primary FR IDs |
|--------|---------|----------------|
| | | |

## 8. Screen specifications

### [Screen name]

Purpose: ...

#### Structure
1. ...

#### Interactions
- Trigger → response

#### States
- Loading:
- Empty:
- Error:
- Success:
- Permission / destructive (if relevant):

#### Responsive behavior
- ...

#### Accessibility
- Keyboard, AT, contrast, reduced motion, WCAG 2.2 AA notes

## 9. States and edge cases

- Empty, loading, error, success, permission, destructive, offline, long content

## 10. Accessibility

WCAG 2.2 AA commitments for this feature. Treat as requirements, not polish.

## 11. Open questions and assumptions

- **Open:** [question]
- **Assumed:** [assumption] `[ASSUMPTION]`

## 12. Implementation notes

Existing components to reuse, new components required, and known feasibility constraints. Do not implement application code.
```

## Writing guidance

- Cover empty, loading, error, success, and relevant permission/destructive states.
- Map screens and flows back to `FR-*` IDs from the PRD.
- Do not invent research findings. Label assumptions as assumptions.
- Prefer the product's existing design system before inventing new patterns.
