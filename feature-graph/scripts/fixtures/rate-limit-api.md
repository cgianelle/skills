# PRD: Per-key API rate limits
## Problem
One integration partner sends bursts that slow the API for everyone.
## MVP
- **FR-1 (P0):** Each API key is limited to 600 requests per minute, enforced across all API instances.
- **FR-2 (P0):** Over the limit, the API returns 429 with a Retry-After header.
- **FR-3 (P1):** Limits are configurable per key by an admin via the existing config file.
## Out of scope
A dashboard. Billing tiers.
