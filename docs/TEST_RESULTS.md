# Academic upgrade test results

Verification used the repository-local Python environment and disposable synthetic SQLite databases. No live application provider was invoked.

| Check | Result |
| --- | --- |
| Full backend suite | 32 passed. All 24 existing tests passed, plus 8 academic upgrade tests. |
| Actual authentication | PyJWT 2.12.1 and bcrypt 5.0.0 ran storage, login, invalid and expired token, and multi-account requests. No authentication stand-ins were used. |
| Shift optimization | Dynamic programming matched exhaustive enumeration for 120 seeded small problems. Additional tests checked mandatory breaks, maximum duration, rejected time windows and the equal-duration baseline. |
| Ride Decision and Earnings Health | Verified arithmetic, economic weight cap, unavailable evidence and owner-scoped HTTP responses. |
| Algorithm Lab | Verified shared synthetic holdout points, confusion counts, caching and authenticated access. |
| Frontend | Lint and production build passed. Lint reported the existing AuthContext Fast Refresh warning. |
| Browser and live providers | Not run. No isolated workspace browser runner was available. |
| Repository status | Git rejected the checkout because of its ownership warning. Settings were left in place. |

## Measured synthetic holdout

Training set: 1,500 fictional rides. Holdout: 500 separate fictional rides, including 48 injected anomalies.

| Algorithm | Results |
| --- | --- |
| Percentile residual threshold | Precision **1.0000**, recall **0.8542**, F1 **0.9213**. TP 41, FP 0, FN 7, TN 452. |
| Segment average rate | MAE **₹27.64**, RMSE **₹39.74**, R² **0.5905**. |
| Isolation Forest and Linear Regression | Not run. scikit-learn was absent from the workspace venv, no workspace wheel was available, and the official registry attempt did not resolve the package. The lab reports these series as unavailable. |

A fictional Uber shift with availability 09:00–20:00, 180 work minutes, 30-minute breaks, 8 km per slot, ₹105/L, 40 km/L and ₹1.20/km maintenance produced **₹716.94** estimated net versus **₹650.89** for its equal-duration baseline, a difference of **₹66.05** using the segment-average fallback.

These figures measure synthetic inputs only. [Methods](ALGORITHMS.md)
