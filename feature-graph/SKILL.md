---
name: feature-graph
description: Orchestrates the feature diamond — product-manager PRD, Kev decision routing, the routed ux-designer and/or architect (in sequence when both are routed, UX signed off by the checker before the architect starts, with a reconciliation loop between them), or a fast path for trivial changes, checker with correction loops, then clean-code plus implementation-checker. Use only when the user invokes /feature-graph or explicitly asks to run the feature graph / persona pipeline from an idea or existing PRD.
disable-model-invocation: true
---

# Feature graph

You are the **orchestrator**, not a persona. Do not write the PRD, UX spec, architecture, check report, build package, implementation report, or application code yourself. Launch the named subagents, pass **file paths** (never document bodies), enforce gates, route loop findings, and count inputs at each merge.

Templates live in this skill: [templates/](templates/).

"Fast path" in this skill means only the routing fast path (`fast=yes`: no specs). Every prompt to a spec writer (`ux-designer`, `architect`) starts with `graph mode, <mode>, no interview`, where `<mode>` is `graph`, `revision`, `refresh`, `reconcile-propose`, `reconcile-reply` or `reconcile-final`. Never say "fast path" to a spec writer. Every `checker` prompt names `mode=<ux-prd|full|normal|prd-only>`.

"Both-routed" means routing.md Final has `ux=run` and `arch=run`.

## Graph

```text
idea → product-manager (relay: PM asks ⇄ you ask user) → prd.md → [ROUTE kev_route.py → routing.md] → [GATE 1: PRD + routing]
   │
   ├→ fast path ── (no specs) ──→ checker (prd-only) → slim build-package.md → [GATE 2] …
   │
   ├→ one spec routed (steps 3–5b, unchanged):
   │     ux-designer → ux.md  or  architect → architecture.md
   │        → checker (normal)
   │            PRD questions ────────────→ product-manager → [GATE 1b] → re-route → re-fan-out routed
   │            spec issues ──────────────→ assigned agent → checker again
   │            ROUTE-* (second spec needed) → joins the both-routed flow below (AD-8 bullets in 5b)
   │            (cap 3 spec rounds)
   │
   └→ both routed (steps 3a–3b, in sequence):
         ux-designer → ux.md → checker (ux-prd) ⇄ loop A: ux-designer revision (cap 3)
           → PASS = UX sign-off
         architect (serves ux.md) → architecture.md → checker (full)
           ⇄ loop B: architect propose → ux-designer reply → architect final → both amend (cap 3)
               technical-limit claim → proof gate → PAUSE → user rules (step 3b)
         PRD-owned findings (any check, incl. RP-n) or upheld claim
           → loop C: product-manager → [GATE 1b] → re-route → restart from UX (cap 3)

   PASS (0 blockers AND 0 warnings; full / normal / prd-only only)
     + build-package.md
     → [GATE 2] → clean-code
                  → implementation-checker
                  → findings → clean-code → re-check
                  (cap 3 impl rounds)
```

**Runs that are not both-routed:** a single routed spec has no edge to the other, which is skipped. **Both-routed runs:** UX runs first; the architect starts only after the checker passes the UX against the PRD, and receives the signed-off `ux.md` as an input it must serve (step 3a). Routing decides which of them run (see **Decision service**).

## Artifacts

Default root: `docs/<slug>/` in the current project.

| File | Writer | When |
|------|--------|------|
| `prd.md` | `product-manager` | Discovery, and PRD revision |
| `routing.md` | `scripts/kev_route.py` (you set **Final** only via `--set`) | After the PRD exists, and again after Gate 1b |
| `ux.md` | `ux-designer` | When routed `run`: after gate 1 / 1b, and spec revision / refresh |
| `architecture.md` | `architect` | When routed `run`: after gate 1 / 1b (both-routed: after UX sign-off), and spec revision / refresh |
| `reconciliation.md` | `architect`, `ux-designer` (by field); orchestrator (bookkeeping only, Rule 2) | Loop B, both-routed runs. Created by the architect on its first `reconcile-propose`; persists across restarts from UX |
| `check-report.md` | `checker` | After each check: `ux-prd` after UX, `full`/`normal` after every routed spec exists (overwritten each check) |
| `build-package.md` | `checker` | `full`, `normal` or `prd-only` PASS only (never `ux-prd`) |
| `implementation-report.md` | `implementation-checker` | After clean-code (overwritten each impl round) |

Slug: kebab-case from the feature name. Create the folder before launching writers. If no project is open, ask where to write.

## Rules

1. **Path-only edges.** Subagent prompts include paths, slug, mode, and issue IDs. Do not paste spec, report or log bodies into later prompts, and never quote a log entry or finding. Reconcile prompts carry paths, mode and `ARCH-UX` IDs only. Never pass an `RP-n` ID to `ux-designer` or `architect`.
2. **You do not do specialist work.** If a subagent is unavailable, say so and stop. Do not impersonate it. **Exception — your only writes to `reconciliation.md`:** Claim check; Status `open` on a refused claim; the Ruling line and Status `upheld`/`open`/`agreed` after a ruling; Status `superseded` + `Superseded by` at Gate 1b approval; the Outcome pointer for `upheld` ("to PRD") and `superseded` ("see Superseded by"); before `reconcile-propose`, clearing Claim check and `Superseded by` on every entry sent to it, and marking earlier Rulings `void` on a sent entry whose Status is `superseded`. Nothing else, and no other field.
3. **Fan-in guard.** Before `checker`, every spec the mode expects exists and is non-empty: `ux-prd` → `ux.md`; `full` → `ux.md` and `architecture.md`; `normal` → every spec whose Final routing is `run`; `prd-only` → none. If a node errors or returns nothing, or a return line disagrees with its report or the IDs sent, do not synthesize a partial package. Report which node failed and stop.
4. **Spec loop.** Scan checker output. Notes never trigger a loop. Blockers and Warnings do. You do **not** stop to ask how to route UX/arch fixes.
5. **PRD first.** If any finding or PRD-review row would change scope/FRs, that is Gate 1b — you approve — before further UX/arch revision.
6. **Caps.** Runs that are not both-routed: spec correction rounds ≤ 3 (spec-round). Both-routed runs: loops A, B and C each ≤ 3, checked **before** launching a round (see **Counters**). Implementation correction rounds ≤ 3. After a cap, stop and show the report. Do not keep spending, and never retry silently.
7. **No silent `clean-code`.** Implementation starts only after a `full`, `normal` or `prd-only` PASS **and** explicit gate 2 approval.
8. **Feature branch.** Implementation never happens on the default branch. Create the feature branch before `clean-code` runs (step 6b).
9. **Routing fails open and only adds.** Skip a spec only when routing.md's Final says `skip` (Kev confident, or the user chose it at a gate). Kev unavailable means the full diamond. Once a spec has run, or `checker` asked for it, it stays `run` for the rest of this feature. You never make a routing call yourself in Kev's place.

## Counters

Runs that are not both-routed use the single **spec-round** counter (steps 5b). Both-routed runs use three counters instead, kept in this conversation:

- **A** (loop A, UX vs PRD), **B** (loop B, architecture vs UX), **C** (loop C, plans vs PRD). Each cap 3, checked before launching a round: "if this round would exceed 3, stop".
- `A` and `B` increment only on a FAIL that starts a round. `C` increments only when Gate 1b approves a changed `prd.md` (content compared with the last approved version, not Status or dates).
- Resets:

  | Event | A | B | C |
  |-------|---|---|---|
  | (a) restart from UX after Gate 1b, and the AD-8 conversions (5b) | 0 | 0 | kept |
  | (b) claim upheld | 0 | 0 | 0 (a following amendment counts as C=1) |
  | (c) claim overruled | kept | 0 | kept |
  | (d) ruling pending | no change | no change | no change |

- **At every stop** (a limit, each ruling, Gate 1b, Gate 2, any node or state failure) show `Loops: A n/3 · B n/3 · C n/3`. At a loop B limit or a ruling, also show the paths to `check-report.md` and `reconciliation.md`.
- **Loop-C keys:** a list of `reconciliation.md` entry keys held in this conversation until Gate 1b approval (step 3a S7).

## Procedure

### 0. Intake

- If the user already supplied a PRD path, skip to **Gate 1** (or treat an already-approved PRD as passed if they say so).
- Otherwise pick `<slug>` and create `docs/<slug>/`.

### 1. Product manager

The PM step is **interactive**, and you run it. A subagent cannot talk to the user directly, so you relay: the `product-manager` subagent owns the questions and the PRD; you own the conversation. Run the **PM relay** (below) in discovery mode with:

- The idea and any notes/paths the user gave
- Output path: `docs/<slug>/prd.md`

When the relay ends with `WRITTEN docs/<slug>/prd.md` and the file exists and is non-empty, continue at step 1b. Do not hand the PM step to the user, and do not tell them to run `/product-manager`.

### PM relay

Used by step 1 (discovery), Gate 1 revise, step 5b (revision), and loop C (step 3a S7, revision). Every `product-manager` prompt says **graph relay mode** plus the mode (discovery or revision), the slug, the output path, and any input paths.

In relay mode the PM never asks the user itself. Each return starts with exactly one of:

- `QUESTIONS` — a numbered batch of 2–4 questions, each optionally with suggested answers.
- `PLAYBACK` — the playback bullets (discovery) or the PRD delta (revision), ending with a request to confirm or correct.
- `WRITTEN <path>` — the PRD is written or amended; a short summary follows.

Loop:

1. Launch `product-manager` (foreground) with the relay prompt.
2. On `QUESTIONS`: ask the user those questions **verbatim** in the main conversation, using the host's interactive question tool when available (`AskUserQuestion` in Claude Code, `AskQuestion` in Cursor), else as plain text. Do not add, drop, reword, or answer any question yourself. If the user asks something back or wants to discuss, let them; their whole reply is the answer.
3. On `PLAYBACK`: show it to the user as-is and ask them to confirm or correct it.
4. Send the user's reply **verbatim** to the **same** PM agent, continuing it with its context intact (`SendMessage` to its agent ID in Claude Code, or the host's resume equivalent). Go to step 2 with its next return.
5. Stop at `WRITTEN <path>`. Confirm the file exists and is non-empty.

**No-change ending (revision mode only).** If, at any `QUESTIONS` or `PLAYBACK` turn, the user says to keep the PRD as it is, end the relay there, before the PM writes anything. Gate 1b then shows "PRD unchanged". This is a no-change ruling: it does not count toward loop C.

The user's answers are their words, not a document body, so relaying them does not break rule 1. If the host cannot continue a subagent, fall back: the PM keeps a running Q&A log at `docs/<slug>/pm-interview.md` (it writes each question batch there; you append the user's reply verbatim under it), and you launch a fresh PM each round with that path. If the user says "stop" or "skip the interview", tell the PM so on the next turn; it writes from what it has and lists the gaps under Open Questions & Assumptions.

### 1b. Route

Run (shell, from the project root):

```bash
python3 /Users/cgianelle/.cursor/skills/feature-graph/scripts/kev_route.py --prd docs/<slug>/prd.md --out docs/<slug>/routing.md
```

It prints one line, `ROUTE ux=run|skip|ask arch=run|skip|ask fast=yes|no|ask source=kev|fallback [reason="…"]`, then the path. It always exits 0. Keep the line; do not open the PRD to second-guess it.

### 2. Gate 1 — approve the PRD

Show the path. Summarize problem, MVP, and P0 FRs in a few bullets. Then show the routing in the same message:

- One row per node (ux-designer, architect, fast path): recommendation and the probability from `routing.md`.
- `source=fallback`: say "Kev unavailable (<reason>). Defaulting to the full diamond." The user may still skip a spec by hand.
- Every `ask` row: ask the user to decide it (run or skip; fast path yes or no).
- The user may override any row.

**Stop.** Ask the user to approve, reject, or revise the PRD, and to settle the routing.

- Reject / revise: run the **PM relay** in revision mode with the path to `prd.md` and the user's feedback verbatim. Do not fan out. Re-run step 1b on the revised PRD, then return to Gate 1.
- Approve: record Final with no `ask` left, e.g.
  `python3 …/kev_route.py --out docs/<slug>/routing.md --set ux=run arch=skip fast=no --by "Gate 1: user"`
  (`fast=yes` requires `ux=skip arch=skip`). If Final is both-routed, continue at step **3a** (S0). If Final is `fast=yes`, continue at **3f**. Otherwise set spec-round counter to 0 and continue at step 3.

### 3. Fan-out (runs that are not both-routed)

Both-routed runs never use this step; they use step 3a. Launch the one agent whose Final is `run`:

**`ux-designer`**

- Prompt opens: `graph mode, graph, no interview`
- Input: path to `prd.md`
- Output: `docs/<slug>/ux.md`
- Graph mode (the agent's "Graph / PRD path"): review PRD from a UX lens; write the UX spec

**`architect`**

- Prompt opens: `graph mode, graph, no interview`
- Input: path to `prd.md`
- Output: `docs/<slug>/architecture.md`
- Graph mode (the agent's "Graph / PRD path"): inherit FRs and PRD vocabulary as the ubiquitous language; tag `[ASSUMPTION]`; write architecture

If both are `skip` but fast path is `no` (the user declined the fast path), skip to step 5 with no specs; `checker` runs in `normal` mode with only `prd.md` and `routing.md`.

### 3a. Sequential specs (both-routed)

Replaces steps 3–5b for both-routed runs. "Stop" means: show the report paths and the `Loops:` line, and wait for the user. Steps 4 (fan-in) and 5 (checker prompt) still apply at S2 and S5.

**S0 — start.** Gate 1 approved, both-routed. Set A=0, B=0, C=0. Loop-C keys empty.

**S1 — UX only.** Launch only `ux-designer`: `graph mode, graph, no interview`, input `prd.md`, output `docs/<slug>/ux.md`. Do not launch `architect` this turn.

**S2 — UX-vs-PRD check.** Fan-in `ux.md` (step 4). Run `checker` with `mode=ux-prd` (step 5).

**S3 — route the `ux-prd` result.**

- PASS → this is the UX sign-off. Go to S4.
- Any Owner `product-manager` → S7.
- Otherwise (FAIL): if A+1 > 3, stop (loop A limit; show `check-report.md`). Else A++, launch `ux-designer` `graph mode, revision, no interview` with paths to `ux.md`, `prd.md`, `check-report.md` and the IDs it owns. Go to S2.

**S4 — architect.** Launch `architect`: `graph mode, graph, no interview` if `architecture.md` is absent, else `graph mode, refresh, no interview`. Inputs: `prd.md`, the signed-off `ux.md`, and `reconciliation.md` if present. Output: `docs/<slug>/architecture.md`. Tell it to treat the signed-off UX as an input it must serve.

**S5 — full check.** Fan-in `architecture.md` (and `ux.md`) (step 4). Run `checker` with `mode=full` (step 5), adding `reconciliation.md` when it exists.

**S6 — route the `full` result.**

- PASS → confirm `build-package.md` exists. Go to **Gate 2** (step 6).
- Any Owner `product-manager` (including `RP-n`): add the `Log entry` key of every `RP-n` finding to loop-C keys. Go to S7. Never send these into loop B.
- Otherwise run **one combined round**:
  1. `needsB` = any `ARCH-UX` finding, or any `SPEC-PRD` owned by `architect`. `needsA` = any `SPEC-PRD` owned by `ux-designer`.
  2. If (`needsB` and B+1 > 3) or (`needsA` and A+1 > 3): stop (loop B and/or loop A limit; show `check-report.md` and `reconciliation.md`).
  3. If `needsB`: B++. If `needsA`: A++.
  4. `ARCH-UX` IDs whose Resolution is `apply agreed outcome` or `follow ruling` skip steps 5–7 and go straight to the amend (step 8).
  5. **Propose (loop B step 1).** For the other `ARCH-UX` IDs (skip steps 5–7 if there are none): first, on each sent entry that already exists in `reconciliation.md`, clear Claim check and `Superseded by`; on an entry whose Status is `superseded`, append `(void: Gate 1b <date>)` to each existing Rulings line (Rule 2). Then launch `architect` `graph mode, reconcile-propose, no interview` with paths to `architecture.md`, `ux.md`, `prd.md`, `check-report.md`, `reconciliation.md` (created if absent) and those IDs. Check the return (below). If it lists `claims=`, go to S8, then continue here.
  6. **Reply (loop B step 2).** If no IDs remain to reply to, skip to step 8. Otherwise launch `ux-designer` `graph mode, reconcile-reply, no interview` with the same paths and the same IDs. Check the return.
  7. **Final (loop B step 3).** If any IDs were countered, launch `architect` `graph mode, reconcile-final, no interview` with the same paths and the countered IDs only. Check the return. If it lists `claims=`, go to S8, then continue here.
  8. **Amend (loop B step 4).** In one turn, launch both agents in `graph mode, revision, no interview` with paths to their spec, `prd.md`, `check-report.md`, `reconciliation.md` (and `ux.md` for the architect). Each gets the `SPEC-PRD` IDs it owns plus the `ARCH-UX` IDs that are now `agreed` or carry an overruled Ruling not marked `void`. Skip an agent with nothing to do. Never send an `open` or `awaiting ruling` entry's ID, or an `RP-n` ID. Wait for both returns. If the architect returned `claims=`, go to S8, then continue here.
  9. Go to S5 (loop B step 5: full check again).
- **Reconcile return check.** `proposed=` equals the IDs sent (`claims=` ⊆ them); `accepted=` ∪ `countered=` equals the IDs sent to reply; `agreed=` ∪ `open=` ∪ `claims=` equals the IDs sent to final. Any mismatch is a failed node (Rule 3): stop and report.
- `open` entries are not amended. Their conflicts come back through the full check under the same ID and count toward B.
- **Stops in the middle of a round** (a failed node, a mismatch) need no log write: entries keep their current state. If the user resumes, first run S8 for every entry still `awaiting ruling`. If S8 upholds a claim, go to S7. Otherwise relaunch only the unfinished step (the step that failed, or the one after the last good return) for the IDs that had not finished, then continue the round. Do not re-count the round.

**S7 — loop C (PRD).**

1. If C = 3, stop (loop C limit; show the report).
2. Run the **PM relay** in revision mode with paths to `prd.md`, `check-report.md`, and `ux.md` / `architecture.md` where they exist, plus the PM-owned IDs. When coming from S8, also give `reconciliation.md` and the upheld entry key.
3. The relay ends as an amendment (PM returns `WRITTEN`; Gate 1b shows the delta) or as a no-change ruling (PM relay **No-change ending**; Gate 1b shows "PRD unchanged").
4. **Gate 1b.** Show the delta or "PRD unchanged" and the `Loops:` line. **Stop.** The user approves, rejects, or revises.
   - Reject / revise: run the relay again with the user's feedback verbatim. Not counted.
   - Approve:
     - C++ only if `prd.md` content changed since the last approved version.
     - For every loop-C key, set the entry's Status to `superseded`, its Outcome to "see Superseded by", and write `Superseded by: Gate 1b <date> (<RP-n> | upheld claim on <key> | interrupted round)`. Clear loop-C keys. Those `RP-n` IDs are retired.
     - Re-run step 1b (it can only add agents). Show any routing change, settle `ask` rows, then `--set` Final.
     - A=0, B=0 (reset (a)). **Restart from UX:** launch `ux-designer` `graph mode, refresh, no interview` with paths to `ux.md`, `prd.md` and `reconciliation.md` if present. This is not a loop A round. Go to S2. At S4 the architect then runs in `refresh`.

### 3b. Technical-limit claims (S8)

Entered from S6 when the architect's return lists `claims=`, and only when no launch is still running.

1. **Proof gate** — on each claimed ID in order, mechanical only (never fetch links or run commands; never judge the argument). It passes if the entry's `Proof:` has at least one item in the shape of `templates/reconciliation-template.md`; every `code:`/`file:` path exists and the line is in range; every `doc:` is an absolute http(s) URL; every `output:` has a command and non-empty output; and, if the entry has an earlier overruled Ruling (void or not), at least one proof item is not among the items that Ruling covered.
   - Refused: write `Claim check: refused: no checkable proof (<shape rule failed>)` and Status `open`. This is a hold without a technical limit.
   - Passed: write `Claim check: accepted for ruling`.
2. **No claim accepted:** resume the round at the next step.
3. **Otherwise PAUSE.** No agent runs and no counter changes while a ruling is pending. Show **one accepted claim per message** (a stop): the entry key, the claim, the proof as recorded, the path to `reconciliation.md`, the `Loops:` line, and the two answers `upheld` / `overruled` (optionally with evidence). The user rules on that claim only. An answer that is neither keeps the run paused; ask again.
4. After each ruling, before showing the next claim, append a Rulings line with the user's words verbatim: `<date> upheld|overruled — proof ruled on: <items> — User evidence: "<verbatim>"` (or `none given`). Set Status:
   - upheld → `upheld`, Outcome "to PRD".
   - overruled, claim from propose or final → `open` (the relaunched step sets it again).
   - overruled, claim from the amend → `agreed` (the agreed outcome stands; the ruling binds the amend).
5. **After the last ruling:**
   - **Any upheld:** A=0, B=0, C=0 (reset (b)). Add the upheld key(s) and every other entry of this round whose Status is not `agreed` to loop-C keys. Do not run the rest of the round. Go to S7.
   - **All overruled:** B=0 (reset (c)). Relaunch, for the overruled IDs only, the step each claim came from (propose, final or amend); the Ruling in the log is binding input. Then continue the round. The round is not re-counted. A new claim from the relaunch goes through S8 again.

### 3f. Fast path (Final `fast=yes`)

Launch no spec writers. Skip step 4. Go to step 5 in **`prd-only` mode**.

### 4. Fan-in

Confirm every expected output file exists and is non-empty: runs that are not both-routed → every routed (`run`) spec; both-routed → `ux.md` only at S2, `ux.md` and `architecture.md` at S5.

- Missing/empty/error: report the failed node. Do not launch `checker`.
- All present: continue.

### 5. Checker

Launch `checker` (foreground subagent) with the mode and **only** these paths:

- `mode=ux-prd` (both-routed, S2), `mode=full` (both-routed, S5), `mode=normal` (not both-routed), or `mode=prd-only` (fast path)
- `docs/<slug>/prd.md`
- `docs/<slug>/routing.md`
- `docs/<slug>/ux.md` — only if routed `run`
- `docs/<slug>/architecture.md` — only if routed `run` and the mode is not `ux-prd`
- `docs/<slug>/reconciliation.md` — `full` mode, only if it exists
- Output: `docs/<slug>/check-report.md` and, on a `full`/`normal`/`prd-only` PASS, `docs/<slug>/build-package.md`

Tell it not to read worker transcripts. Expect a return line:
`PASS|FAIL blockers=n warnings=n owners=<list> classes=ARCH-UX:n,SPEC-PRD:n mode=<mode>`

Pick the branch from the return line, then collect IDs from the Issues tables of `check-report.md` only (`ID | Class | Owner | PRD change? | Log entry | Resolution needed`). If the counts in the line disagree with the tables, or `mode=` differs from the mode you named, the checker node failed: stop and report (Rule 3). A finding whose Resolution is "orchestrator state error" (an entry left `awaiting ruling` or `upheld` at a full check) is also a failed node per Rule 3: stop and report with the `Loops:` line; never count B or launch `reconcile-propose` for it.

### 5b. Spec loop (runs that are not both-routed)

Both-routed runs route at step 3a S3/S6 instead. Read `check-report.md` (and PRD-review tables in `ux.md` / `architecture.md`) enough to route — do not paste those files into later subagent prompts.

**PRD questions first** (checker owner `product-manager`, or PRD-review rows that ask to change scope/FRs):

1. If spec-round would exceed 3, stop. Show the report. Do not loop.
2. Run the **PM relay** in revision mode with paths to `prd.md`, `check-report.md`, and `ux.md` / `architecture.md` where they exist, plus the issue IDs the PM owns. The PM relays any questions it has for the user through you and plays back the delta before it amends the file.
3. **Gate 1b:** show the PRD delta from the PM's `WRITTEN` summary. **Stop.** User approves, rejects, or revises.
   - Reject / revise: run the PM relay in revision mode again with the user's feedback verbatim. Do not fan out until approved.
   - Approve: increment spec-round. Re-run step 1b on the revised PRD (it can only add agents to the previous Final; if Kev is down it keeps the previous Final). Show any routing change and settle `ask` rows with the user, then `--set` Final. If the new Final is now both-routed, do not re-fan-out in parallel: join step 3a with spec-round retired, A=0, B=0, C = PRD amendments approved so far, and restart from UX (`ux-designer` `refresh`, or `graph` if `ux.md` is absent → S2; S4 then uses the architect in `refresh`, or `graph` if `architecture.md` is absent). Otherwise **re-fan-out every agent whose Final is `run`** (PRD changed; their specs are stale), then return to step 4.

**Routing blockers next** (`ROUTE-*` IDs: a skipped spec turned out to be needed):

1. If spec-round would exceed 3, stop. Show the report. Do not loop.
2. Increment spec-round. Record it: `kev_route.py --out docs/<slug>/routing.md --set <node>=run fast=no --by "checker ROUTE-n"`.
3. If the run now becomes both-routed, it **joins the sequential flow** (step 3a) and spec-round retires; from here on only A, B and C count:
   - **Architecture-only run gains UX** (`--set ux=run fast=no`): A=0, B=0, C = PRD amendments approved so far. Launch `ux-designer` `graph mode, graph, no interview` → S2 → loop A → S4 with the architect in `refresh` → S5.
   - **UX-only run gains architecture** (`--set arch=run fast=no`): A=0, B=0, C = PRD amendments approved so far. If the same report has UX-owned findings, they form loop A round 1: A=1, `ux-designer` `graph mode, revision, no interview` with those IDs → S2. Otherwise the clean check counts as UX sign-off → S4 with the architect in `graph`.
4. Otherwise launch the newly needed agent **fresh** (`graph mode, graph, no interview`: path to `prd.md`, output path), plus any agents that already ran and also own findings this round (`graph mode, revision, no interview`). Then return to step 4.
5. On the fast path, this ends the fast path: continue as a normal run.

**Otherwise Blockers or Warnings** (owners `ux-designer`, `architect`, and/or `both`):

1. If spec-round would exceed 3, stop. Show the report. Do not loop.
2. Increment spec-round. In one turn, launch the assigned agents in `graph mode, revision, no interview`. Each revision prompt includes: paths to their spec, `prd.md`, `check-report.md`, and the issue IDs they own.
3. Return to step 4 (fan-in), then checker again.

**PASS** (`blockers=0` and `warnings=0`): confirm `build-package.md` exists. Continue to Gate 2.

Notes do not trigger a loop.

### 6. Gate 2 — approve the build package

Reached only after a `full`, `normal` or `prd-only` PASS. Show paths to `check-report.md` and `build-package.md`, and in both-routed runs the `Loops:` line. Summarize what will be built. **Stop.** Ask the user to approve implementation.

- Reject / revise: do not launch `clean-code`.
- Approve: set impl-round counter to 0. Continue.

### 6b. Feature branch

Before launching `clean-code`, check the current git branch.

- On the default branch (`main`/`master`): if the working tree has uncommitted changes unrelated to this feature, stop and ask. Otherwise create and switch to `<prefix>/<slug>`, where `<prefix>` follows the repo's existing branch naming for the tool running this graph (e.g. `claude/`, `cursor/`).
- Already on a non-default branch: stay on it.
- Not a git repo: say so and continue.

Pass the branch name to `clean-code` and `implementation-checker` and tell them to stay on it. Do not commit or push unless the user asks.

### 7. Implement

Launch `clean-code` (foreground subagent) with:

- Path to `docs/<slug>/build-package.md`
- Write mode: implement the package; do not reopen product/UX/arch unless blocked

Require a return of files touched and test status. You still do not write the code yourself.

### 8. Implementation checker

Launch `implementation-checker` (foreground subagent) with **only** paths:

- `docs/<slug>/build-package.md`
- `docs/<slug>/ux.md` — only if it exists
- `docs/<slug>/architecture.md` — only if it exists
- The file list from the implementer summary
- Output: `docs/<slug>/implementation-report.md`

Expect: `PASS|FAIL blockers=n warnings=n owners=...`

### 8b. Implementation loop

- **PASS:** done. Show the report path and what was built.
- **FAIL with owners only `clean-code`:** if impl-round would exceed 3, stop and show the report. Else increment impl-round, launch `clean-code` fix-from-report with paths to `implementation-report.md` and `build-package.md` plus issue IDs, then return to step 8.
- **FAIL with spec owners** (`product-manager`, `ux-designer`, `architect`): stop. The code is not the right place to invent a spec. Show the report. Do not send those IDs to `clean-code`.

## Decision service

Routing asks a [Kev](https://jaredpalmer.com/blog/introducing-kev) decision model three questions about `prd.md` (`needs_ux`, `needs_architecture`, `change_size`). Questions and thresholds live in [routing-questions.json](routing-questions.json); tune them there and check with `kev_route.py --eval scripts/fixtures/labels.json`.

- **Backends**, tried in order: `$KEV_URL`, LM Studio `http://127.0.0.1:1234`, `kev.serve` `http://127.0.0.1:8008`. The first that answers `POST /v1/systemone` wins. Model: `$KEV_MODEL`, else a `kev*` id from `/v1/models` (prefers 9B, 4B, 0.8B), else `kev-latest`. `$KEV_API_KEY` adds a bearer token.
- **Check it:** `python3 …/kev_route.py --probe`.
- **Official server** (if LM Studio does not serve `/v1/systemone`): `git clone https://github.com/jaredpalmer/kev.git && cd kev && uv sync --extra serve && uv run --extra serve python -m kev.serve --run jaredpalmer/kev-9b --port 8008`. Kev-27B (~51 GB bf16) does not fit a 48 GB Mac. GGUFs that lack Kev's pointer head cannot answer at all.
- **Unavailable** (not reachable in 2 s, error, malformed answer, or 40 s total): the script prints `source=fallback`, routing.md says why, and Final defaults to the full diamond. The graph never stops for it.

## Standalone vs graph

Users may invoke `/product-manager`, `/ux-designer`, `/architect`, `/checker`, `/implementation-checker`, or `/clean-code` directly. This skill is only the diamond. Do not drag those standalone runs into the full graph unless the user asked for `/feature-graph`.
