---
title: Project Constitution
---

# Project Constitution

## Core Principles

1. **Library-First**: Features must begin as reusable library functions before being exposed via API or UI. No business logic in route handlers.
2. **Security by Default**: All endpoints require authentication unless explicitly marked public. Secrets never appear in logs or error messages.
3. **Test Everything**: Every new feature must have automated tests covering happy path, error path, and edge cases before merge.

## Constraints

- No external dependencies without explicit approval
- All database migrations must be reversible
