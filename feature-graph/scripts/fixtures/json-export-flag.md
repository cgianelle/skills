# PRD: JSON output for `export`
## Problem
Scripts that call `mytool export` have to scrape the human-readable table.
## MVP
- **FR-1 (P0):** `mytool export --json` prints the same records as a JSON array to stdout. Without the flag, output is unchanged.
## Out of scope
New fields, filtering, other commands.
