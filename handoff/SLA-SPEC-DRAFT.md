# SLA spec text for the run 7 feature (DRAFT 1, for the owner to correct)

Written 2026-12-17 from AGENTS.md ("SLA tracking" is in the product description), the discovery docs (no SLA code exists, F-0048) and the current code: `Job` has `id`, `technicianId`, `customerName`, `startTime`, `endTime`, `status` (SCHEDULED, COMPLETED, CANCELLED); `POST /api/jobs` books a job; `PATCH /api/jobs/{jobId}/status` closes it; `GET /api/technicians/{id}/jobs` lists a technician's jobs; the React calendar shows them. Open ADRs to respect: ADR-004 (errors mapped to `ApiError` in one place), ADR-016 (status change under the service lock), ADR-017 (status body checked by hand). This text is what the owner pastes in the first chat message of the run.

## Text to paste

```
Feature 4: SLA tracking for jobs (backend and React frontend).

Every job gets a priority and a resolution due time, and shows whether it is on track.

1. Priority. POST /api/jobs accepts an optional "priority" with the text P1, P2 or P3. When it is missing the job is P3. Any other value gives 400 with the usual ApiError message naming the field "priority" (not echoing the value). The job keeps its priority; there is no way to change it after booking.
2. Clock start. The SLA clock starts when the job is booked (the booking time, not the job's startTime). The server takes the booking time from an injectable clock so tests can fix it. The new field is "createdAt".
3. Resolution due time ("slaDueAt"), computed from createdAt:
   - P1: 4 hours later, around the clock.
   - P2: 8 business hours later. Business hours are Monday to Friday, 09:00 to 17:00. Time outside business hours does not count; a job created outside business hours starts counting at the next opening.
   - P3: 3 business days later, at the same time of day as createdAt. Saturday and Sunday are skipped. A job created on a weekend counts from Monday at 09:00.
   All times are the server's local date and time, as the existing job times are. No holidays, no time zones.
4. SLA state ("slaState"), computed when the job is read, not stored:
   - MET: the job is COMPLETED and was closed at or before slaDueAt.
   - BREACHED: the job is COMPLETED after slaDueAt, or still SCHEDULED and now is after slaDueAt.
   - AT_RISK: SCHEDULED and less than 25 percent of the whole SLA window is left (window = slaDueAt minus the clock start).
   - ON_TRACK: SCHEDULED and not AT_RISK.
   - NOT_APPLICABLE: the job is CANCELLED.
   The closing time is stored when the status changes ("closedAt"); the status change keeps its current rules (ADR-016, ADR-017).
5. API. Job responses (the booking response and GET /api/technicians/{id}/jobs) add priority, createdAt, slaDueAt, slaState and, for a closed job, closedAt. Jobs already in the mock data get priority P3 and createdAt equal to their startTime minus one day, so the data stays valid.
6. Frontend. In the technician calendar each job shows its priority and slaState as a badge, and its due time on hover or in the job details. BREACHED and AT_RISK are visually distinct and not shown by colour alone. The booking form gets a priority select with P3 preselected. No new page.
7. Not in scope: holidays, time zones, pause or stop of the clock, notifications, changing the priority after booking, SLA reports, persistence beyond the in-memory data.
8. Tests: each priority, a P2 job that crosses a weekend, a P3 job created on a weekend, the five states, invalid priority, the closed job's closedAt; backend and frontend tests for the badge and the form.
```

## Points for the owner to correct
1. Resolution only. The text has one target (resolution), not a response and a resolution target. Say if you want both.
2. Same numbers as run 6 (P1 4 h, P2 8 business hours, P3 3 business days), so the arithmetic is familiar. The AT_RISK threshold (25 percent of the window) is my choice.
3. The mock-data rule in point 5 (`createdAt` = `startTime` minus one day) is my choice; the alternative is `createdAt` null and state NOT_APPLICABLE, which adds a case.
4. Booking time is the clock start, not `startTime`: a job booked today for next week would otherwise get a due time before it starts.
5. The forced spec-change event after `plan` (RUN-PLAN-7) needs something in this text to change. Suggestion: P2 from 8 to 6 business hours, or the AT_RISK threshold from 25 to 50 percent; the second one changes tests and the frontend badge less. Your call.
6. Risk to name in the plan: the memory experiment designed this same SLA feature (ADR-025 and ADR-026 on `exp/memory-arch`, spec v3.0 on `demo/sla-tracking`). The run must not read those branches. `next_id.py adr` on `final/sla-react` (checked 2026-12-17, read-only) returns ADR-025 because it also sees ADR-024 on `demo/tech-jobs-paging`; the first ADR of the run is therefore ADR-025, which equals the experiment's number (a number clash with the experiment branch only, not with this one).
