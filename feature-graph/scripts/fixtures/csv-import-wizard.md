# PRD: CSV contact import
## Problem
Customers move from spreadsheets and re-type hundreds of contacts by hand.
## MVP
- **FR-1 (P0):** Upload a CSV, map its columns to contact fields, preview the first 20 rows, then import.
- **FR-2 (P0):** Rows that fail validation are listed with the reason and can be downloaded.
- **FR-3 (P1):** Imports over 5,000 rows run in the background and notify the user when done.
## Out of scope
Excel files, deduplication against existing contacts.
