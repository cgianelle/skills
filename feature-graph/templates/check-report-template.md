# Check Report Template

Checker output. Written only by the `checker` agent from `prd.md`, `routing.md`, the routed spec files, and `reconciliation.md` when present (never from worker chats).

```markdown
# Check report: [Feature / Product Name]

**Status:** PASS | FAIL
**Last updated:** [date]
**Mode:** ux-prd | full | normal | prd-only (fast path)   *(echo the mode named in the prompt; never infer it)*
**Inputs expected:** [n] (per `routing.md` Final: `prd.md`, `routing.md`, + routed specs)
**Inputs received:** [n]
**Sources:**
- PRD: [path]
- Routing: [path] — Final `ux=… arch=… fast=…`
- UX: [path] | n/a (skipped per routing.md)
- Architecture: [path] | n/a (skipped per routing.md) | context only (`ux-prd` mode)
- Reconciliation: [path] | n/a (not present) | context only (`ux-prd` mode)
- Previous `check-report.md`: read only to reuse IDs for carried-over findings, not as evidence | n/a

## Fan-in

- [ ] `prd.md` exists and is non-empty
- [ ] `routing.md` exists and its Final has no `pending`
- [ ] `ux.md` exists and is non-empty — *only if `ux=run`*
- [ ] `architecture.md` exists and is non-empty — *only if `arch=run` and mode is not `ux-prd`*
- [ ] Mode matches routing — `ux-prd` and `full` require a both-routed Final (`ux=run arch=run`); otherwise FAIL

If any expected box is unchecked: **FAIL**. Do not write `build-package.md`. Stop after this report.

In `ux-prd` mode, `architecture.md` and `reconciliation.md` are never expected; if present they are context only and never a source of `ARCH-UX` findings.

## Verdict

**PASS** if blocking = 0 **and** warnings = 0. Notes do not fail. **FAIL** otherwise. Do not write `build-package.md` on FAIL, and never in `ux-prd` mode (a `ux-prd` PASS is the UX sign-off only).

| Blocking | Warnings | Notes |
|----------|----------|-------|
| n | n | n |

## 1. Coverage

Every P0 `FR-*` (and relevant NFRs) must appear in UX and architecture, or be explicitly deferred. In `ux-prd` mode the Architecture column reads `n/a (ux-prd mode)`.

| FR / NFR | Priority | UX | Architecture | Status |
|----------|----------|----|--------------|--------|
| FR-1 | P0 | mapped / missing / deferred / n/a (skipped) | mapped / missing / deferred / n/a (skipped) | ok / gap |

## 2. Consistency

Conflicts between PRD, UX, and architecture (a screen the architecture cannot serve, an AD that contradicts an FR, NFR vs UX, a row in the architecture's UX review section, etc.).

| ID | Severity | Class | Owner | Docs | Conflict | Resolution needed |
|----|----------|-------|-------|------|----------|-------------------|
| C-1 | Blocker / Warning | ARCH-UX \| SPEC-PRD | ux-designer \| architect \| both \| product-manager | | | |

## 3. Completeness

Missing empty/error/loading states, untestable requirements, silently filled open questions, unnamed assumptions.

| ID | Severity | Class | Owner | Gap | Where |
|----|----------|-------|-------|-----|-------|
| G-1 | Blocker / Warning / Note | ARCH-UX \| SPEC-PRD | ux-designer \| architect \| both \| product-manager | | |

## 4. Language & context

Same terms across PRD, UX, and architecture (or an explicit conflict). Every P0 FR maps to an owning bounded context when a context map exists. A missing language table on a small inherited-context slice is not a gap; a rename that contradicts the PRD is.

| ID | Severity | Class | Owner | Finding | Resolution needed |
|----|----------|-------|-------|---------|-------------------|
| L-1 | Blocker / Warning / Note | ARCH-UX \| SPEC-PRD | architect \| both \| product-manager | | |

## 5. Routing backstop

For each spec routed `skip` (both on the fast path): was skipping safe? Raise `ROUTE-n` Blockers when an FR needs the skipped spec (see the checker's Routing backstop lens). Write "All routed specs present; nothing skipped." when nothing was skipped. Skipped in `ux-prd` mode (write "Skipped: ux-prd mode.").

| ID | Severity | Class | Owner | Skipped spec | FR(s) that need it | Resolution needed |
|----|----------|-------|-------|--------------|--------------------|-------------------|
| ROUTE-1 | Blocker | SPEC-PRD | ux-designer \| architect | ux.md / architecture.md | FR-n | run <agent> |

## 6. Reconciliation

`full` mode only, when `reconciliation.md` exists; otherwise write "n/a (no reconciliation log)" or "n/a (ux-prd mode)". Current entry state only; never earlier rounds or History. `superseded` entries need only a `Superseded by` line.

| Entry | Status | Complete | Specs match | PRD (FR-28) | Proof and ruling |
|-------|--------|----------|-------------|-------------|------------------|
| C-n | open / agreed / superseded / … | yes / gap / skipped (conflict no longer present) | yes / no / n/a | ok / RP-n / n/a | n/a / ok / gap |

### Compromises vs PRD

One row per `agreed` Outcome that contradicts `prd.md` or only works if the PRD changes.

| ID | Log entry | PRD line | Conflict |
|----|-----------|----------|----------|
| RP-1 | C-n | FR-n / section | |

## Issues

Every Blocker and Warning must have an ID, Class, Owner, PRD change?, and Resolution needed. Notes have no Owner and do not trigger a loop. These tables are the only per-finding routing data the orchestrator reads; one row per ID.

### Blockers (must fix before build-package)

| ID | Class | Owner | PRD change? | Log entry | Resolution needed |
|----|-------|-------|-------------|-----------|-------------------|
| B-1 | ARCH-UX \| SPEC-PRD | ux-designer \| architect \| both \| product-manager | yes \| no | [key] \| — | |

### Warnings

| ID | Class | Owner | PRD change? | Log entry | Resolution needed |
|----|-------|-------|-------------|-----------|-------------------|
| W-1 | ARCH-UX \| SPEC-PRD | | yes \| no | [key] \| — | |

### Notes

1. ...

## Do not invent

Open questions from the input docs that an implementer must not silently fill.

- ...
```

## Writing guidance

- Fresh context only. Read the files at the given paths. Do not assume worker intent beyond what is written.
- Count inputs against the routed set in `routing.md`. Partial sets are FAIL, not a soft merge. A spec routed `skip` is not missing; whether it should have been skipped is the Routing backstop's question.
- Blockers are contradictions, missing P0 coverage, missing required artifacts, or a language table that contradicts the PRD. Warnings are P1 gaps, thin ADs, and unnamed context edges. A missing language table on a small inherited-context slice is not a gap.
- **Owner** is who must act: `ux-designer`, `architect`, `both`, or `product-manager` (scope/FR change required). `ROUTE-*` Blockers are owned by the agent whose spec was skipped. Assign `product-manager` when the spec cannot be fixed without changing the PRD.
- Notes never fail the run and never get an Owner.
- **Mode** is named in the prompt (`ux-prd`, `full`, `normal`, `prd-only`); echo it in the header and the return line. With no mode named (standalone), use `prd-only` if asked, else `normal`. Never infer `ux-prd` or `full`.
- **Class** (every Blocker and Warning): `ARCH-UX` when the architecture and the UX disagree — owner always `both`, only in `full` mode, and the finding ID is the `reconciliation.md` entry key. `SPEC-PRD` when a spec and the PRD disagree — exactly one owner, never `both` (split the finding). In `ux-prd` mode every finding is `SPEC-PRD`. `ROUTE-*` findings are `SPEC-PRD`.
- **PRD change?** is `yes` exactly when Owner is `product-manager`. A spec that misreads the PRD is owned by that spec's agent, with `PRD change? = no`.
- **Log entry** is filled for `RP-n` findings (the entry key of the compromise) and for "apply agreed outcome" / "follow ruling" findings (the entry key); otherwise `—`.
- **`RP-n`** (Reconciliation lens step 1): an agreed outcome that contradicts the PRD or needs it to change. `SPEC-PRD`, owner `product-manager`, `PRD change? = yes`. Other Reconciliation-lens findings reuse the entry key as `ARCH-UX`, owner `both`.
- **One row per ID:** when two lenses raise the same entry key, merge into one row with the higher severity and the combined resolution. A live conflict wins routing.
- **Stable IDs:** you may read your previous `check-report.md` only to reuse IDs of carried-over findings, for every class, never as evidence. `ARCH-UX` IDs equal log entry keys. `RP-n` IDs retire when their entry is superseded. Retired IDs are never reused.
