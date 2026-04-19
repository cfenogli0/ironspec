---
title: Technical Plan
---

# Technical Plan

## Constraints

- Node.js 20 LTS required
- PostgreSQL 15 as the primary database
- Redis required for session management
- All API responses must include request-id header
- Maximum response time of 500ms at p95 for all endpoints
