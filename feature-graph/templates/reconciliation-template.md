# Reconciliation Template

Loop B working document for both-routed feature-graph runs: `docs/<slug>/reconciliation.md`. The `architect` creates it from this template on its first `reconcile-propose`. It persists across restarts from UX. The `checker` reads it in `full` mode and never writes it.

```markdown
# Reconciliation log: [Feature / Product Name]

**Slug:** [slug]
**Last updated:** [date]
**Sources:**
- PRD: [path]
- UX: [path]
- Architecture: [path]
- Check report: [path]

## Entries

### C-n

- **Status:** open | agreed | awaiting ruling | upheld | superseded
- **Conflict:** [one paragraph: what the architecture and the UX disagree on]
- **Proposal:** [the architect's current proposal]
- **Reply:** accept | counter: [the ux-designer's alternative]
- **Final position:** concede | hold | hold: technical-limit   *(only after a counter)*
- **Outcome:** [the agreed design (`agreed`) | the remaining disagreement (`open`) | to PRD (`upheld`) | see Superseded by (`superseded`)]
- **Claim:** [the architect's technical-limit claim, if any]
- **Proof:**
  - code: [repo-relative path]:[line][-end]
  - doc: [absolute http(s) URL] — [one sentence on what it shows]
  - output: [command]
    ```text
    [real output]
    ```
  - file: [absolute path]:[line or page]
- **Claim check:** accepted for ruling | refused: no checkable proof ([shape rule failed])
- **Rulings:**
  - [date] upheld | overruled — proof ruled on: [items] — User evidence: "[verbatim]" | none given
- **Superseded by:** Gate 1b [date] ([RP-n] | upheld claim on [key] | interrupted round)
- **History:** *(optional, one free-text line per round; never validated)*
  - [round]: [one line]
```

## Fields and writers

A field is written **only** by its writer. Never edit the other party's field.

| Field | Writer | Content |
|-------|--------|---------|
| Status | writer of the step that changes it (see transitions) | `open`, `agreed`, `awaiting ruling`, `upheld`, `superseded` |
| Conflict | architect | one-paragraph statement of the disagreement |
| Proposal | architect | current proposal (step 1, `reconcile-propose`) |
| Reply | ux-designer | `accept` or `counter: <alternative>` (step 2, `reconcile-reply`) |
| Final position | architect | after a counter only: `concede`, `hold`, or `hold: technical-limit` with a claim (step 3, `reconcile-final`) |
| Outcome | writer of the Status | the agreed design (`agreed`), the remaining disagreement (`open`), or a pointer (`upheld`: "to PRD"; `superseded`: "see Superseded by"). A refused claim leaves it as written until the next step edits it |
| Claim, Proof | architect | the current technical-limit claim and its proof in the shape below |
| Claim check | orchestrator | `accepted for ruling` or `refused: no checkable proof (<shape rule failed>)` |
| Rulings | orchestrator | one line per ruling, never edited except to append `(void: Gate 1b <date>)`: date, `upheld`/`overruled`, the proof items ruled on, `User evidence:` verbatim (or `none given`) |
| Superseded by | orchestrator | `Gate 1b <date> (<RP-n> \| upheld claim on <key> \| interrupted round)` |
| History | either agent | optional; nothing validates it |

## Status transitions (the only ones)

| From step | Writer | New Status |
|-----------|--------|------------|
| propose (new or reopened entry) | architect | `open` |
| UX reply `accept` | ux-designer | `agreed` |
| architect final `concede` | architect | `agreed` |
| architect final `hold` | architect | `open` (counts toward loop B) |
| architect makes a claim (propose, final or amend) | architect | `awaiting ruling` |
| proof gate refuses the claim | orchestrator | `open` (a hold without a technical limit) |
| user upholds the claim | orchestrator | `upheld` |
| user overrules a claim made in propose or final | orchestrator | `open` (the relaunched step sets Status again) |
| user overrules a claim made in the amend | orchestrator | `agreed` (the agreed outcome stands; the ruling binds the amend) |
| Gate 1b approval (amended or no-change) for a key sent to loop C | orchestrator | `superseded`, with `Superseded by` |

## Reopening an entry

A conflict re-raised in a later round reuses its entry (`### <same ID>`). On `reconcile-propose` for an existing entry:

- **Orchestrator, before dispatch:** clears Claim check and `Superseded by` on each sent entry; on an entry whose Status is `superseded`, appends `(void: Gate 1b <date>)` to each existing Rulings line.
- **Architect, in propose:** clears Reply, Final position, Outcome, Claim and Proof (it may summarise them in one History line), writes the new Proposal, and sets Status `open`.
- **Relaunch after an overruled claim (S8):** the architect may clear Claim and Proof or leave them in place; either passes. The Rulings line keeps the proof ruled on for the new-proof rule.

## Proof shape (technical-limit claims)

A `Proof:` list of one or more items, each exactly one of:

- `code: <repo-relative path>:<line>[-<end>]`
- `doc: <absolute http(s) URL>` plus one sentence on what it shows
- `output: <command>` followed by a fenced block of real output
- `file: <absolute path>:<line or page>` for a local source outside the project

The orchestrator's proof gate is mechanical: at least one item in the shape; every `code:`/`file:` path exists and the line is in range; every `doc:` is an absolute http(s) URL; every `output:` has a command and non-empty output; and, if the entry has an earlier overruled Ruling (void or not), at least one item that Ruling did not cover. The gate never fetches links or runs commands. The user judges the merits.

## Writing guidance

- Edit in place. Each field holds its **current** value. One entry per conflict, keyed by the checker's `ARCH-UX` finding ID (never an `RP-` ID).
- A technical-limit claim **never settles a conflict by itself.** Only the user's ruling does. Only the architect makes claims, only in loop B, only on an entry it was sent. The Claim field holds the current claim.
- Agreed outcomes must stay inside `prd.md`. A compromise that contradicts the PRD or needs it to change is raised by the checker as `RP-n` and goes to Gate 1b, never settled here.
- An overruled Ruling binds both agents: the Outcome must not depend on the rejected limit and the architecture must not cite it. Rulings on a `superseded` entry, and lines marked `void`, no longer bind.
- In `refresh`, treat `superseded` entries as void and follow the approved PRD.
- The ux-designer never makes or answers claims.
