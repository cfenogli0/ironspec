---
title: Task Manager Application
---

# Task Manager Application

A web application for managing personal and team tasks with real-time collaboration.

## Feature 1: User Authentication

Users must be able to register, log in, and manage their account securely.

### Acceptance Criteria

- [ ] User can register with email and password
- [ ] User can log in and receive a session token
- [ ] User can reset password via email link
- [ ] Invalid credentials return a 401 error

### In Scope

- Registration with email and password
- Login endpoint returning JWT token
- Password reset via email

### Out of Scope

- Social login (Google, GitHub)
- Two-factor authentication
- Single sign-on (SSO)

## Feature 2: Dashboard

Users can view a personalized dashboard showing their task summary and recent activity.

### Acceptance Criteria

- [ ] Dashboard displays total tasks and completion percentage
- [ ] Recent activity feed shows last 10 actions
- [ ] Dashboard loads in under 500ms

### In Scope

- Task summary widgets
- Activity feed component
- Performance budget enforcement

### Out of Scope

- Real-time updates via WebSocket
- Custom widget configuration
