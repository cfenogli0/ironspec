---
title: Reporting Service
---

# Reporting Service

A service that generates and exports reports from application data.

## Feature 1: Report Generation

Users can generate reports from their data in PDF and CSV formats.

### Acceptance Criteria

- [ ] User can request a PDF report for a date range
- [ ] User can request a CSV export of raw data
- [ ] Report generation completes within 30 seconds

### In Scope

- PDF report generation
- CSV data export
- Date range filtering

### Out of Scope

- Real-time streaming reports
- Custom report templates

## Feature 2: Report Delivery

Generated reports are delivered to the user via download or email.

### Acceptance Criteria

- [ ] Download link is available immediately after generation
- [ ] Email delivery sends the report as an attachment

### In Scope

- Download endpoint with presigned URL
- Email delivery with attachment

### Out of Scope

- Slack or Teams delivery
- FTP upload
