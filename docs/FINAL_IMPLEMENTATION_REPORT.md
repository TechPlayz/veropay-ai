# VeroPay AI 2.0 academic innovation upgrade

This upgrade keeps the existing React/FastAPI app, both fairness engines, SQLite schema and [original project attribution](../CREDITS.md). It adds two navigation destinations and two in-page tools.

- **Shift Planner** uses dynamic programming for 30-minute slots, a four-hour daily planning limit, a two-hour continuous-work limit and user-configured breaks. Its comparison schedule works for the same number of minutes.
- **Ride Decision** shows four normalized criteria, effective weights, contributions, and a deterministic explanation on each owned ride.
- **Algorithm Lab** compares measured baseline and model results on the same synthetic holdout. The charts and confusion matrix use cached measurements.
- **Earnings Health Index** uses filtered, owner-scoped completed jobs with explicit coverage and no stored duplicate indicators.

All 32 backend tests passed with real JWT and bcrypt, including existing login, ride save, Dashboard and isolation tests. Frontend lint and build passed. scikit-learn was unavailable and the optional installation attempt was blocked. The baseline metrics are measured and the model comparison remains unverified in that runtime. No browser runner was available. [Detailed results](TEST_RESULTS.md)

Development and tests used only workspace files and disposable synthetic databases. No actual dotenv contents, credentials, existing databases or browser profiles were inspected. No live application providers, tracking, remote deploys or ownership overrides were used. [Privacy](../PRIVACY.md) · [Launch](../README.md#launch-the-synthetic-demo)
