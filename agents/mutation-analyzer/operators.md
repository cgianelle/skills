# Mutation operators

Each mutant applies exactly **one** operator at **one** site. Cite the ID in the report.

| ID | Operator | Examples | Catches tests that… |
|----|----------|----------|---------------------|
| `MO-AR` | Arithmetic swap | `+`↔`-`, `*`↔`/`, `%`→`*`, `x + 1`→`x`, `++`↔`--` | never check computed values |
| `MO-RL` | Relational / boundary | `<`↔`<=`, `>`↔`>=`, `==`↔`!=`, `<`→`>` | skip the edge value (off-by-one) |
| `MO-LG` | Logical | `&&`↔`\|\|`, drop `!`, `a && b`→`a` | test only one branch of a compound condition |
| `MO-CN` | Constant / literal | `0`↔`1`, `n`→`n+1`, `""`→`"x"`, `true`↔`false`, empty collection | don't pin magic numbers or defaults |
| `MO-RV` | Return value | return `null`/`None`/`undefined`, empty list/string/map, `0`, `!result`, the input unchanged | ignore what a function returns |
| `MO-ST` | Statement deletion | remove a call, assignment, `await`, `save()`, event emit, cache write | never assert side effects |
| `MO-CF` | Condition forced | `if (c)`→`if (true)` / `if (false)`, ternary picks one arm, loop body runs 0 times | never exercise the other path |
| `MO-EX` | Error path removed | delete a `throw`/`raise`, swallow an exception, skip a validation/guard, remove an early return | never test invalid input |
| `MO-SP` | Spec boundary | break the exact edge case an `FR-*` / acceptance criterion names (threshold, limit, permission, state transition) | miss the behavior the spec actually promises |

## Choosing mutants

- Domain logic first: rules, calculations, validation, state transitions, authorization. Skip logging, message text, dead code, and pure wiring.
- `MO-SP` needs a spec (`--feature` or a build package/PRD path). Name the `FR-*` in the mutant row.
- Prefer mutants a reasonable test **should** kill. A mutant that only changes performance or an unobservable internal is likely `EQUIVALENT` — skip it rather than spend a run.
- One site per mutant. Never stack two operators.

## Equivalent mutants

A mutant is `EQUIVALENT` only when no input can observe a difference, e.g. `i < len` → `i != len` in a loop that increments by 1 from below, or mutating a value that is immediately overwritten. Write the reason. "Hard to test" is not equivalent — it is a gap.
