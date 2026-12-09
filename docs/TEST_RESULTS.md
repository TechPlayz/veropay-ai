# College upgrade test results

Updated 9 December 2026. Verification used the repository-local Python environment, disposable synthetic SQLite files and mocked providers. No live provider was called.

| Check | Result |
| --- | --- |
| Backend foundation | 5 tests passed. |
| College upgrade services | 6 tests passed covering fairness arithmetic, validation, reproducible model/fallback evaluation, additive schema, owner scope, idempotency, payouts and unknown scores. |
| Full backend discovery | Executed, with one import error in the API suite. PyJWT and bcrypt were unavailable. 13 API cases were not run with real authentication. Official registry installation did not resolve the required packages in this workspace. |
| Synthetic FastAPI smoke | Passed with import stand-ins and a test-only identity override. Verified seed totals, ownership, save and payout flow, dashboard, both intelligence endpoints, simulation and unavailable provider responses. This did not verify bcrypt, JWT issuance or real login. |
| Frontend lint | Passed with the existing auth-context Fast Refresh warning. |
| Frontend production build | Passed. A first build flagged a large entry bundle. Lazy-loading the dashboard split the final JavaScript into two chunks under 400 kB and cleared the warning. |
| Isolated browser smoke | Not run. No workspace-local browser runner was available. |
| Real provider, OCR model and existing-data verification | Not run. |

## Measured synthetic holdout results

Training set: 1,500 fictional rides. Evaluation set: 500 independently generated fictional rides, with 48 injected anomalies.

| Method used in this runtime | Actual metrics |
| --- | --- |
| Percentile threshold (statistical fallback) | Precision 1.0000, recall 0.8542, F1 0.9213 |
| Segment average rate (statistical fallback) | MAE ₹27.64, RMSE ₹39.74, R² 0.5905 |
| Isolation Forest and Linear Regression | Not evaluated because scikit-learn could not be installed locally. |

These figures measure performance only on the synthetic holdout. [Methodology](ALGORITHMS.md)
