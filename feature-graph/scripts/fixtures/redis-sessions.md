# PRD: Move sessions to Redis
## Problem
Sessions live in process memory, so every deploy logs everyone out and we cannot run more than one API instance.
## MVP
- **FR-1 (P0):** Sessions are stored in Redis with the same 14-day TTL.
- **FR-2 (P0):** Any API instance can read any session.
- **FR-3 (P1):** If Redis is down, requests fail closed with 503, not as logged-out users.
## Out of scope
Changing the login flow or cookie format. Users should notice nothing.
