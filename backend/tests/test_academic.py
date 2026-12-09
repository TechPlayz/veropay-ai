import json
import unittest
from itertools import combinations
from random import Random

from pydantic import ValidationError

from app.services.earnings_health import earnings_health
from app.services.earnings_models import get_evaluation_lab, get_models
from app.services.ride_decision import DecisionWeights, score_ride
from app.services.shift_optimizer import ShiftRequest, make_shift, select_slots


def feasible(indices, rest, maximum):
    streak = 1
    for left, right in zip(indices, indices[1:]):
        if right == left + 1:
            streak += 1
            if streak > maximum:
                return False
        else:
            if right - left - 1 < rest:
                return False
            streak = 1
    return True


class ShiftOptimizerTests(unittest.TestCase):
    def test_dynamic_program_matches_exhaustive_enumeration(self):
        generator = Random(302)
        for _ in range(120):
            values = [generator.randint(-4, 12) for _ in range(8)]
            limit, rest, streak = generator.randint(1, 8), generator.randint(1, 3), generator.randint(1, 4)
            solutions = [chosen for count in range(limit + 1)
                         for chosen in combinations(range(len(values)), count) if feasible(chosen, rest, streak)]
            expected = max(sum(values[i] for i in chosen) for chosen in solutions)
            selected = select_slots(values, limit, rest, streak)
            self.assertIn(tuple(selected), solutions)
            self.assertEqual(sum(values[i] for i in selected), expected)
        self.assertEqual(select_slots([-1, -4, 0], 2, 1), [])

    def test_shift_matches_baseline_duration_and_respects_bounds(self):
        request = ShiftRequest(start="09:00", end="20:00", platform="Uber", max_work_minutes=240,
                               break_minutes=60, fuel_type="Petrol", energy_price=105, efficiency=45,
                               maintenance_per_km=1.2, distance_per_slot=8)
        plan = make_shift(request)
        self.assertEqual(plan["method"], get_models().methods["prediction"])
        self.assertEqual(plan["recommended"]["work_minutes"], plan["baseline"]["work_minutes"])
        self.assertLessEqual(plan["recommended"]["work_minutes"], 240)
        self.assertGreaterEqual(plan["improvement"], 0)
        for strategy in ("recommended", "baseline"):
            slots = plan[strategy]["slots"]
            indices = [int(slot["start"][:2]) * 2 + (slot["start"][3:] == "30") for slot in slots]
            self.assertTrue(feasible(indices, 2, 4))
            self.assertTrue(all("09:00" <= slot["start"] < slot["end"] <= "20:00" for slot in slots))
        with self.assertRaisesRegex(ValueError, "availability"):
            make_shift(request.model_copy(update={"start": "20:00", "end": "09:00"}))


class RideDecisionTests(unittest.TestCase):
    def test_weighted_score_and_explanation(self):
        result = score_ride({"distance_km": 8, "v2": {"inputs": {"target_hourly": 200}, "net_hourly": 100,
                            "fairness_ratio": 80, "total_km": 10, "energy_cost": 35, "maintenance_cost": 10}},
                            DecisionWeights())
        self.assertEqual(result["score"], 71)
        self.assertEqual(result["assessment"], "Borderline")
        self.assertIn("Strongest: Operating cost efficiency", result["explanation"])
        self.assertIn("Weakest: Net hourly profitability", result["explanation"])
        self.assertEqual(sum(item["contribution"] for item in result["criteria"]), 71)

    def test_missing_and_zero_weights(self):
        with self.assertRaises(ValidationError):
            DecisionWeights(profitability=0, fairness=0, pickup=0, operating=0)
        self.assertIsNone(score_ride({}, DecisionWeights())["score"])
        partial = score_ride({"distance_km": 7, "v2": {"total_km": 10, "fairness_ratio": 90}},
                             DecisionWeights(profitability=80, pickup=30, fairness=10))
        self.assertEqual(partial["score"], 75)
        self.assertEqual([item["weight"] for item in partial["criteria"]], [0, 25, 75, 0])
        self.assertIsNone(partial["criteria"][0]["score"])

    def test_economic_signals_share_weight(self):
        ride = {"distance_km": 8, "v2": {"inputs": {"target_hourly": 200}, "net_hourly": 100,
                 "fairness_ratio": 80, "total_km": 10}}
        result = score_ride(ride, DecisionWeights(profitability=100, fairness=100, pickup=1, operating=0))
        self.assertEqual([item["weight"] for item in result["criteria"]], [32.5, 32.5, 35, 0])
        self.assertIsNone(score_ride(ride, DecisionWeights(pickup=0, operating=0))["score"])


class EarningsHealthTests(unittest.TestCase):
    def test_measured_components_and_unknown_payout(self):
        rows = [{"actual_payout": 100, "expected_payout": 100, "operating_cost": 20,
                 "fairness_score": 90, "work_date": f"2026-12-0{i}", "health_snapshot": json.dumps(
                     {"total_minutes": 30, "inputs": {"target_hourly": 200}})} for i in range(1, 4)]
        rows.append({**rows[0], "actual_payout": None, "fairness_score": None, "work_date": "2026-12-04"})
        result = earnings_health(rows)
        self.assertEqual(result["score"], 90)
        self.assertEqual(result["coverage"], 100)
        self.assertEqual([item["score"] for item in result["components"]], [100, 80, 90, 80, 100])
        self.assertEqual(result["components"][4]["sample"], 3)
        self.assertIn("Record missing payouts", result["suggestions"][0])
        self.assertTrue(all(item["score"] is None for item in earnings_health(rows[:2])["components"]))
        self.assertIsNone(earnings_health(rows[:2])["score"])


class EvaluationLabTests(unittest.TestCase):
    def test_cached_holdout_pairs_and_confusion_counts(self):
        report = get_evaluation_lab()
        self.assertIs(report, get_evaluation_lab())
        self.assertEqual(report["training_count"], 1500)
        self.assertEqual(report["evaluation_count"], len(report["points"]))
        self.assertEqual(report["injected_count"], 48)
        for method in [report["baseline"], *([report["model"]] if report["model"] else [])]:
            self.assertEqual(sum(method[key] for key in ("tp", "fp", "fn", "tn")), 500)
            self.assertEqual(method["tp"] + method["fn"], 48)
        self.assertTrue(all((point["model"] is not None) == (report["model"] is not None)
                            for point in report["points"]))
