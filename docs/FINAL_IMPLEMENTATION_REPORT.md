# VeroPay AI 2.0 college upgrade

The existing React/FastAPI application now connects analyses to completed jobs, recorded payouts, dashboard totals and anomaly review. Users can compare the original fairness engine with a more detailed energy and time model, run side-by-side simulations, and estimate net earnings using fictional training data. The redesigned pages share the same navigation, typography and form styling. Original SYNAPTRIX 2026 attribution remains in the [README](../README.md).

SQLite initialization adds nullable operating snapshots, linked job fields and an index that enforces one completed job per analysis. The upgrade never infers the owner of legacy analyses or a historical payout. Tests exercised the schema only on disposable synthetic stores. Date filters use job dates for earnings and creation dates for recent analyses. Net earnings include paid records with known operating costs, and the average fairness excludes missing scores.

The separate demo creates a fresh local database and signs in through standard authentication. It has 42 fictional analyses, 38 completed jobs and 36 recorded payouts. The launch instructions and optional dependency commands are in the [README](../README.md#local-setup-and-verification).

The 11 available backend tests, supplemental synthetic API smoke, frontend lint and frontend build passed. The registry operation did not supply PyJWT, bcrypt or scikit-learn, so real authenticated integration and scikit-learn metrics remain unverified. The labelled statistical fallback was evaluated with a separate holdout. Desktop/mobile browser interaction was not verified. Git's ownership warning blocked Git status and no settings were changed. [Results](TEST_RESULTS.md)

No live provider calls, model downloads, personal-data access, existing-database migration or remote deployment occurred. [Data handling](../PRIVACY.md)
