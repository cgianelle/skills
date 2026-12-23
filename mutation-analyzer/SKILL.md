---
name: mutation-analyzer
description: Standalone entry point - delegates to the mutation-analyzer subagent to inject bugs into code and measure how well the existing tests catch them.
disable-model-invocation: true
---

# /mutation-analyzer

Standalone entry point for the `mutation-analyzer` subagent.

Delegate this request to the `mutation-analyzer` subagent, passing the user's arguments through verbatim
(paths, `--diff [base]`, `--feature <slug>`, `--repo`, `--budget <n>`, `--operators <ids>`). Do not do the
specialist work yourself, and do not pull this run into the feature-graph pipeline.

With no arguments it analyzes the current diff. Relay its one-line verdict and report path to the user.
If it asks whether to route findings to `clean-code`, that question is the user's to answer.
