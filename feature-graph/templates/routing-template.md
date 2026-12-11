# Routing: {{slug}}

Decision record for which feature-graph nodes run. Written by `scripts/kev_route.py`. The orchestrator changes only the **Final** section, and only through `kev_route.py --set`. Do not hand-edit the `kev-route` comments: the script and the checker read them.

**Last routed:** {{date}}
**PRD:** `{{prd}}`
**Source:** {{source_line}}

## Kev answers

| Question | Type | Result | Probabilities |
|----------|------|--------|---------------|
{{answers_rows}}

Thresholds: run if P ≥ {{t_run}}, skip if P ≤ {{t_skip}}, otherwise ask. Fast path: yes if P(trivial) ≥ {{t_fast_yes}} and both specs skip; ask if P(trivial) ≥ {{t_fast_ask}}; otherwise no.

## Recommendation

| Node | Recommended | Why |
|------|-------------|-----|
{{recommended_rows}}

<!-- kev-route recommended {{recommended_kv}} -->

## Final

Set at Gate 1 (and again at Gate 1b). `pending` means the gate has not decided yet. Nothing downstream of Gate 1 runs on `pending`.

<!-- final:start -->
{{final_block}}
<!-- final:end -->

## Decision log

<!-- log:start -->
{{log_block}}
<!-- log:end -->
