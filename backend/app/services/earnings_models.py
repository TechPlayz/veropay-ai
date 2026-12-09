"""Deterministic synthetic training, evaluation, and optional sklearn estimators."""

from functools import lru_cache
from math import sqrt
from random import Random
from statistics import mean

PLATFORMS = ("Uber", "Rapido", "Swiggy", "Zomato", "Blinkit", "Porter", "Other")
PERIODS = ("Morning", "Afternoon", "Evening", "Night")
PLATFORM_EFFECT = (14, 4, 9, 11, 6, 19, 0)
PERIOD_EFFECT = (0, 8, 22, -5)


def synthetic_records(count: int, seed: int) -> list[dict]:
    rng = Random(seed)
    records = []
    for _ in range(count):
        i, j = rng.randrange(len(PLATFORMS)), rng.randrange(len(PERIODS))
        distance = round(rng.uniform(1.5, 20), 2)
        minutes = round(10 + 2.4 * distance + rng.uniform(0, 22), 1)
        costs = round(distance * rng.uniform(2.6, 5.8) + rng.choice([0, 0, 0, 9]), 2)
        expected = round(28 + 8.5 * distance + 1.7 * minutes + PLATFORM_EFFECT[i] + PERIOD_EFFECT[j], 2)
        injected = rng.random() < 0.085
        signal = rng.choice([-0.58, -0.33, 0.37, 0.68]) * expected if injected else 0
        actual = round(max(0, expected + rng.gauss(0, 0.065 * expected) + signal), 2)
        records.append({"platform": PLATFORMS[i], "period": PERIODS[j], "distance": distance,
                        "minutes": minutes, "costs": costs, "expected": expected,
                        "actual": actual, "injected": injected})
    return records


def prediction_features(row):
    return [row["distance"], row["minutes"], row["costs"],
            *[int(row["platform"] == platform) for platform in PLATFORMS[1:]],
            *[int(row["period"] == period) for period in PERIODS[1:]]]


def anomaly_features(row):
    relative_gap = (row["actual"] - row["expected"]) / max(row["expected"], 1)
    return [relative_gap, abs(relative_gap), (row["actual"] - row["expected"]) * 60 / max(row["minutes"], 1)]


class EarningsModels:
    def __init__(self, train, test):
        self.isolation = self.regression = None
        try:
            from sklearn.ensemble import IsolationForest
            from sklearn.linear_model import LinearRegression
        except ImportError:
            pass
        else:
            self.isolation = IsolationForest(n_estimators=96, contamination=0.085, random_state=27, n_jobs=1)
            self.isolation.fit([anomaly_features(row) for row in train])
            self.regression = LinearRegression().fit(
                [prediction_features(row) for row in train],
                [row["actual"] - row["costs"] for row in train],
            )

        residuals = sorted(abs(anomaly_features(row)[0]) for row in train)
        self.threshold = residuals[int(0.915 * len(residuals))]
        self.rates = {
            (platform, period): mean(row["actual"] / row["minutes"] for row in train
                                     if row["platform"] == platform and row["period"] == period)
            for platform in PLATFORMS for period in PERIODS
        }
        self.training_count = len(train)
        self.holdout = test
        self.metrics = self.evaluate(test)

    @property
    def methods(self):
        return {"anomaly": "Isolation Forest" if self.isolation is not None else "Percentile threshold (statistical fallback)",
                "prediction": "Linear Regression" if self.regression is not None else "Segment average rate (statistical fallback)"}

    def anomaly_scores(self, rows):
        if not rows:
            return []
        if self.isolation is not None:
            return [-float(value) for value in self.isolation.decision_function([anomaly_features(row) for row in rows])]
        return self.baseline_anomalies(rows)

    def baseline_anomalies(self, rows):
        return [abs(anomaly_features(row)[0]) - self.threshold for row in rows]

    def predictions(self, rows):
        if self.regression is not None:
            return [float(value) for value in self.regression.predict([prediction_features(row) for row in rows])]
        return self.baseline_predictions(rows)

    def baseline_predictions(self, rows):
        return [self.rates[row["platform"], row["period"]] * row["minutes"] - row["costs"] for row in rows]

    def evaluate(self, test):
        return self._measure(test, self.anomaly_scores(test), self.predictions(test))

    def _measure(self, test, scores, predicted):
        actual = [row["actual"] - row["costs"] for row in test]
        tp = sum(score > 0 and row["injected"] for score, row in zip(scores, test))
        positives = sum(score > 0 for score in scores)
        injected = sum(row["injected"] for row in test)
        precision, recall = tp / max(1, positives), tp / max(1, injected)
        squared_errors = [(value - estimate) ** 2 for value, estimate in zip(actual, predicted)]
        center = mean(actual)
        return {"training_count": self.training_count, "evaluation_count": len(test), "injected_count": injected,
                "tp": tp, "fp": positives - tp, "fn": injected - tp,
                "tn": len(test) - positives - injected + tp,
                "precision": precision, "recall": recall, "f1": 2 * tp / max(1, positives + injected),
                "mae": mean(abs(value - estimate) for value, estimate in zip(actual, predicted)),
                "rmse": sqrt(mean(squared_errors)),
                "r2": 1 - sum(squared_errors) / sum((value - center) ** 2 for value in actual)}


@lru_cache(maxsize=1)
def get_models():
    return EarningsModels(synthetic_records(1500, 2026), synthetic_records(500, 2027))


@lru_cache(maxsize=1)
def get_evaluation_lab():
    models = get_models()
    holdout = models.holdout
    baseline_predictions = models.baseline_predictions(holdout)
    baseline = models._measure(holdout, models.baseline_anomalies(holdout), baseline_predictions)
    evaluated = models.predictions(holdout) if models.regression is not None else [None] * len(holdout)
    return {
        "training_count": models.training_count, "evaluation_count": len(holdout),
        "injected_count": baseline["injected_count"],
        "baseline": baseline,
        "model": models.metrics if models.isolation is not None else None,
        "points": [{"actual": round(row["actual"] - row["costs"], 2),
                    "baseline": round(predicted, 2),
                    "model": round(model, 2) if model is not None else None}
                   for row, predicted, model in zip(holdout, baseline_predictions, evaluated)],
    }


def review_jobs(jobs, models):
    comparable = [
        {"id": job["id"], "platform": job["platform"], "minutes": job["duration"],
         "expected": job["expected_payout"], "actual": job["actual_payout"]}
        for job in jobs if job["expected_payout"] and job["actual_payout"] is not None
    ]
    return [
        {**row, "score": round(score, 5), "flagged": score > 0,
         "reason": f"Received payout is {abs(anomaly_features(row)[0]):.0%} "
                   f"{'below' if row['actual'] < row['expected'] else 'above'} the expected payout."
                   if row["actual"] != row["expected"] else "Received payout matches the expected payout."}
        for row, score in zip(comparable, models.anomaly_scores(comparable))
    ]
