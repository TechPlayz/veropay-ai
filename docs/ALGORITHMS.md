# Fairness, anomalies and earnings prediction

## Fairness

Version 1 retains the hackathon's deterministic formula, which adds base fare, fuel, maintenance, time and fixed traffic/weather/platform adjustments. It caps the offered-to-benchmark score at 100% and uses the original recommendation thresholds.

Version 2 uses the current ride and editable operating assumptions.

- Travel distance is trip distance plus unpaid pickup distance. Total time includes trip time, pickup travel and waiting.
- Energy expense is total distance divided by efficiency, multiplied by the unit price. Petrol and diesel use litres, CNG uses kilograms and EV uses kWh. Maintenance is per kilometre. Tolls add to the operating cost.
- Expected payout is the offered fare less the assumed deduction. Estimated net earnings equal that expected payout minus operating expense. Net per hour divides by total hours.
- Gross fair compensation equals operating expense plus target earnings for the total time, divided by one minus the deduction rate. The gap is the positive difference between fair compensation and the offer. The ratio is offered fare divided by fair compensation. A zero benchmark has no ratio. The capped version is the dashboard score.
- The simulator runs these same calculations twice without writing ride or job rows. Completed jobs linked to new analyses retain a Version 2 estimate. Older jobs with no stored score remain unscored. Actual payouts are separate worker-recorded amounts.

Scores and shortfalls are estimates based on selected costs and targets. They do not establish verified payment obligations.

## Synthetic machine-learning evaluation

The data generator creates 1,500 training rides with seed 2026 and 500 independent evaluation rides with seed 2027. The generator varies platform, time period, distance, minutes, estimated costs and payouts. It injects large payout deviations into a small subset. The holdout has 48 injected anomalies.

**Isolation Forest.** If scikit-learn is available, train 96 trees with a fixed random state on signed payout residual ratio, its magnitude and residual per hour. Training uses the features without record labels. A positive anomaly score after sign inversion is flagged for review. The app presents an observable expected-versus-received difference to help interpret the flag. That difference describes the record and does not explain individual tree decisions.

**Linear Regression.** Train on distance, minutes, anticipated operating costs, platform and time period. The regression target is received payout minus operating costs. The actual payout, expected payout and anomaly label are excluded from prediction features. Train and evaluate on separate datasets. Extreme forecasts are labelled when inputs are outside the generated range.

**Statistical fallbacks.** If scikit-learn is unavailable, the anomaly feature uses an upper percentile of the training-set absolute payout residual. The earnings feature uses a training-set average gross rate per minute by platform and time period, scaled by planned minutes and reduced by estimated costs. These are the methods verified in this workspace. [Evaluation results](TEST_RESULTS.md)

## Shift Planner

The planner covers same-day half-hour slots from 06:00 to 22:00, a maximum of four hours of work, and a two-hour limit per uninterrupted block. The user selects a minimum break of 30, 60, 90 or 120 minutes. Infeasible clock windows receive an actionable error. A schedule with no positive net option may be empty.

Each slot is scored by the existing predictor using a 30-minute planned trip, the selected platform, a clock-period category and the estimated slot cost. Cost is distance × (energy price ÷ efficiency + maintenance per kilometre). Slot predictions are converted to integer paise for exact comparisons. The planner assumes one modeled trip per worked slot, excludes unmodeled demand, tolls and positioning between slots, and applies these limits as planning constraints only.

Let F(i, r, c) be maximum additional net earnings from slot i with r work slots left and c consecutive work slots immediately before it. Let v[i] be the slot value, b the break length in slots and C the streak limit.

- Base case is 0 when r = 0 or i is beyond the availability window.
- Idle choice is F(i + 1, r, 0) when c = 0, and F(i + b, r, 0) otherwise.
- Work choice is v[i] + F(i + 1, r − 1, c + 1) when c < C.
- F is the maximum of the feasible choices. A stored choice reconstructs the schedule. The earliest feasible baseline uses the same number of work slots and inserts the required breaks.

For n candidate slots and m maximum work slots, time and memo space are O(nmC). Reconstruction is O(n). The model prediction stage is separate.

## Ride Decision

All criterion scores are bounded to 0–100. The four scores are net hourly earnings ÷ saved positive target × 100, the Version 2 fair compensation ratio, paid trip distance ÷ total distance × 100, and 100 × (₹5/km) ÷ (energy plus maintenance cost per total kilometre). Zero energy and maintenance cost scores 100 for that criterion. Tolls and payout size are excluded from the unit-cost score. Undefined denominators leave the affected criteria unknown.

Default weights are 40, 25, 20 and 15. Normalize positive weights on available criteria, then cap the combined profitability and fairness share at 65% when at least one efficiency criterion is active. This limits overlap in the economic signals while retaining relative weights within each group. The weighted sum needs at least two active dimensions across economics, pickup and operating efficiency. Thresholds are 75 for Favourable and 50 for Borderline, with lower scores Unfavourable. The strongest and weakest explanations use active criterion scores. Time and auxiliary space are O(k) for k criteria.

## Earnings Health Index

Use only completed jobs in the active filters. Components are bounded to 0–100.

| Component | Weight | Formula |
| --- | ---: | --- |
| Payment reliability | 25% | Share of known payouts at least 95% of their known positive expectation. |
| Hourly target attainment | 25% | 100 × total received less operating costs, divided by the sum of each job's saved hourly target × saved hours. |
| Fairness | 20% | Arithmetic mean of known fairness scores. |
| Operating cost efficiency | 15% | 100 × (1 − sum of known costs ÷ received payout on those same jobs). |
| Consistency | 15% | 100 × (1 − population standard deviation ÷ mean) across work dates with a complete payout record. |

Each component needs three eligible observations with the required values. The index requires at least three available components and averages their scores using renormalized weights. Missing payouts or costs reduce coverage. Zero recorded payouts count as observations. Consistency excludes dates with any unknown payout, and requires a positive mean. The descriptive result uses O(n) time and O(n + d) auxiliary space for n jobs and d work dates. It has no credit or predictive interpretation.

## Comparison in the Algorithm Lab

Both trained models, when available, are evaluated on the same 500 held-out rows as their statistical baselines. Report TP, FP, FN and TN against injected labels, precision = TP/(TP + FP), recall = TP/(TP + FN), and F1 as their harmonic mean. Regression reports average absolute error, square root of average squared error, and R² = 1 − residual sum of squares / total sum of squares. Scatter points reuse the same actual net per row for both series. Each method's metrics are measured independently.

Anomaly baselines sort n training residuals in O(n log n) time and O(n) space. An Isolation Forest with t trees and subsamples of size s uses roughly O(ts log s) training time for balanced trees and O(ts) tree storage. Dense least-squares fitting with n rows and p features is typically O(np²) for n ≥ p, with O(np) feature storage. The process caches the trained predictors and comparison, including O(h) scatter points for h holdout records. The generated pay pattern and injected anomalies do not represent live demand or validation on real payouts. [Measured results](TEST_RESULTS.md)
