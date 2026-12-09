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
