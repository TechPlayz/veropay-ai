# VeroPay AI 2.0 implementation roadmap

This is the proposed follow-on to Phase 0. Extend the existing React pages, FastAPI routers and deterministic engine in place. Keep the SYNAPTRIX 2026 attribution for team RUNTIME ERRORS. Decisions below are design proposals. [Original attribution](../README.md#-team) · [Current architecture](CURRENT_ARCHITECTURE.md) · [Audit findings](PROJECT_AUDIT.md)

## Data model and compatibility

- **Canonical work record.** Extend the existing owner-scoped `jobs` model and retain its IDs and existing response fields. Introduce a lifecycle such as offered → accepted → completed → closed, with rejected and canceled branches. Keep payment state independently as awaiting payout, partially paid, matched or requiring review. This distinction allows declined offers and unpaid completed jobs to be represented without counting them as collected earnings. Preserve event times, local time zone, source, platform and optional platform job reference. Use integer minor units plus currency in new monetary records and convert at legacy response boundaries.
- **Analysis snapshots.** Add an owner-scoped assessment entity linked to a job or owner-scoped draft, with engine version, rounded and underlying values needed for decisions, input provenance, coverage, assumptions and calculation breakdown. Preserve legacy response names such as `expected_fare` and `fairness_score` through an adapter. Keep assessments independent of payments. Historical fair fare and actual payout are distinct facts.
- **Payments and evidence.** Use payment records and allocations that can link several payouts to a job or a batch payout to several jobs. Record timestamp, currency, amount, platform reference, component type and import provenance. Keep receipts and dispute events separately, with per-owner access and retention. Store the worker's confirmed extracted fields and any necessary references, and control attachment retention independently.
- **Migration.** Add versioned SQLite migrations and explicit foreign-key handling. Start with additive nullable fields and indexes for owner/date, identity and joins. Test fresh and legacy synthetic schemas and verify old response contracts. Historical jobs can carry existing values forward as legacy estimates with unknown score where fidelity is uncertain. Existing `rides` lacks ownership and a mapping to `jobs`. Quarantine it from user-facing queries and attach records only with reliable provenance. Never infer ownership from close timestamps, cities, fares or numeric primary keys. Preserve prior results during additive rollout and define rollback for schema versions and feature flags. [Existing DDL](../backend/app/init_db.py#L77) · [Ride insert](../backend/app/routes/rides.py#L46)
- **Transition.** Keep current route paths and preserve compatible representations for authorized callers. Public access to private ride and chat operations is an intentional compatibility break. Put authenticated writes behind a common service and transaction. Add an idempotency key scoped to the owner and operation and a unique constraint for verified external IDs per owner/platform. A retry should recover the same result, and a repeated UI submit should not create duplicate work or earnings. Make analysis preview and saving explicit. Keep legacy routes as adapters during transition, with a single canonical write per action. Compare old/new projections using synthetic fixtures before switching reads.

## Recommended implementation order

### 1. Establish a safe, reproducible baseline

Declare the missing auth dependencies, establish supported Python/Node versions and a repeatable offline test arrangement, and load configuration once at startup. Separate database path configuration from source and use a disposable synthetic database. Replace loopback calls with shared HTTP transport and normalized errors. Protect ride and chat routes, remove global context, enforce owner-scoped queries, and add bounded intake for public onboarding and OCR. Replace misleading mock analysis display and route navigation with a real result path before the feature is demonstrated. Keep external services behind mocked adapters in development.

**Exit criteria.** Two synthetic accounts have independent details, lists, dashboard data and chat context. Unauthorized requests fail before provider use. Legacy ownerless analyses appear in neither account. Startup cannot accidentally use a real data file in tests. Test valid/invalid credentials, expired sessions, 401 handling, upload limits, and provider-disabled flows. [Current routes](CURRENT_ARCHITECTURE.md#backend-routes-and-browser-consumers)

### 2. Unify the job lifecycle and payment reconciliation

Implement the migration and canonical lifecycle. Connect Add Ride → result → save/history → Dashboard while retaining legacy API shapes. A completed job can carry an offer, an independent estimated fair fare, an expected platform payout and confirmed payments. Reconcile by verified platform/job reference first. Propose ambiguous matches for review with amount and date evidence. Make deductions, bonuses, partial payments, refunds and missing payouts visible. Keep immutable import events or an audit history for corrections.

**Exit criteria.** Synthetic end-to-end tests cover preview/save, duplicate retries, delete or archive behavior, backdated jobs, partial payments, batch payouts, rounding and currency boundaries. Replaying a payment import leaves balances stable. Financial differences can be traced to their operands.

### 3. Adaptive Fairness Engine 2.0 and cross-platform analytics

Keep the current deterministic calculation as a versioned baseline. Add versioned configurable rates for worker/vehicle type, energy cost and target hourly earnings, plus components for pickup, idle time and documented costs when known. Make overrides explicit and store every selection and its source. Handle petrol, CNG and EV with appropriate units, conservative defaults and uncertainty where measurements are missing. Compare adaptive estimates with the fixed baseline on synthetic scenarios. Require sufficient samples before adapting from worker history, with bounded changes and a documented fallback.

Build a single owner-scoped analytics query layer over canonical jobs and allocated payments. Normalize platform names and date/currency units while preserving source labels. Publish gross and net earnings, collected vs pending pay, paid/active time, earnings per hour/km, score coverage, and comparable platform/shift cohorts. Report score averages only over scored rows with the eligible/scored counts and consistent time windows. Supply explicit unknown states for missing weather, payouts and scores. Sort by event date and time zone, and avoid attributing multiple-platform hours twice when shifts overlap.

**Exit criteria.** Boundary and invariant tests show correct units, finite values, reproducible historical estimates, stable thresholds, and correct comparisons across dates and platforms. Dashboard and History reconcile to the same owner-scoped underlying data. [Baseline formulas](PROJECT_AUDIT.md#fairness-engine-baseline)

### 4. Advanced OCR and dispute management

Add bounded receipt ingestion with local image/PDF decoding, page and pixel limits, crop and rotation support, and platform-aware extraction of ID, timestamps, currency, fare, fees and payout. Preserve confidence and provenance per field and present confirm/edit before saving. Reject or review ambiguous results such as miles displayed as kilometres, fees confused with payouts, and incorrect years. Keep images transient by default and enforce deletion for any retained attachments.

Turn complaint drafting into an owner-scoped case with open/reviewed/resolved states, linked evidence, editable drafts, and an event trail. Clearly label baseline estimates and independently confirmed payment discrepancies in drafts. Provide copy/export review before any external action. Evaluate OCR field-level exact match and review rate on synthetic receipt layouts, including malformed inputs. Test dispute ownership, evidence deletion and exact provenance of exported figures.

### 5. Isolation Forest and earnings prediction

Train an optional Isolation Forest on synthetic reconciled job features such as payout residuals, cost-adjusted rate, time and distance, with normalized platform and shift cohorts. Compare to simple threshold/MAD baselines. Seed injected anomalies including duplicates, partial payouts and plausible outliers. Evaluate precision/recall at a review budget, stability across cohorts and behavior on sparse groups. Expose anomaly score, model version and observed factors that prompted a review, and keep rule-based reconciliation separate from a statistical anomaly.

Predict net earnings or net earnings per hour for candidate shifts using a historical median baseline and simple regularized regression before testing more complex regressors. Features should be known when planning, with temporal/group splits to guard against leakage and coverage by platform/time band. Report MAE in ₹, error by cohort and interval coverage. Use explicit missingness and low-data fallback. Store synthetic generator seeds, feature contracts, fitted model versions and evaluation metadata. Synthetic metrics establish behavior on the generated distribution. Real-world predictive quality stays unverified.

### 6. What-if simulation and constrained shift optimization

Reuse the same versioned cost and prediction functions for what-if changes to hours, platform mix, fuel price, demand and mileage. Run without writing completed jobs or payments. Show baseline and scenario net earnings, uncertainty, and incremental costs. A scenario can feed candidate shift values to the optimizer.

Use candidate time slots and a transparent objective such as maximizing predicted net earnings with optional uncertainty penalties. Enforce user availability, maximum work duration, minimum rest, no overlap, preferred location/platform constraints, breaks and travel between assignments. Start with a small deterministic search or dynamic programming baseline, then consider a constraint solver if scope warrants it. Provide feasible alternatives or a reason a request is infeasible. Test constraints independently, compare small instances with exhaustive enumeration, and show what changes when a constraint or forecast changes.

### 7. Context-aware AI copilot

Extend existing Chat using authenticated, narrow read-only data access for job summaries, reconciliation, dispute drafts, comparison windows and planning. Build authoritative context server-side and cite the underlying record, time range and model version. Send the minimum information needed, keep private account data out of grounded web queries, bound history by tokens/turns and separate service errors from message history. Keep a deterministic fallback for unavailable providers. Use consent for optional transfers and explicit user review for any action beyond reading or drafting.

**Exit criteria.** Synthetic evaluations test cross-account isolation, missing data, hostile text in imported evidence, unsupported questions, safe tool permissions and factual grounding. Ask common gig-work questions with expected record citations and verify the assistant reports unavailable data when relevant.

## College demonstration

Demonstrate one synthetic job from offer through assessment, completion and split payment. Show its expected versus received payout, receipt review, dispute draft and dashboard entry. Use the same synthetic dataset for a side-by-side what-if shift, a constrained schedule and an explainable anomaly. Keep provider integrations mocked for reproducibility, disclose synthetic evaluation where results are presented, and preserve the original authorship throughout.
