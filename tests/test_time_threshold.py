import csv
import json
import unittest

import networkx as nx
import numpy as np

from src.build_network import GRAPH_FILE
from src.time_threshold import analyze_thresholds, capped_metrics
from src.transfer_ablation import OUTPUT, MetroAblation


class ThresholdTests(unittest.TestCase):
    def test_cap_per_pair_before_averaging(self):
        result = capped_metrics(np.array([0, 60, 90, np.inf]), 60)
        self.assertEqual(result["mean_capped_min"], 45)
        self.assertEqual(result["over_limit_reachable_od"], 1)
        self.assertEqual(result["unreachable_od"], 1)
        self.assertEqual(result["lost_or_over_od"], 2)

    def test_scenarios_and_saved_tables(self):
        orders = json.loads((OUTPUT / "summary.json").read_text(encoding="utf-8"))["fixed_orders"]
        rows, routes = analyze_thresholds(MetroAblation(nx.read_graphml(GRAPH_FILE)), orders)
        for name, data in [("time_threshold", rows), ("long_detours", routes)]:
            with (OUTPUT / (name + ".csv")).open(encoding="utf-8-sig", newline="") as f:
                saved = list(csv.DictReader(f))
            self.assertEqual(saved, [{k: "" if v is None else str(v) for k, v in row.items()}
                                     for row in data])
        singles = {r["station"]: r for r in rows if r["strategy"] == "single" and r["limit_min"] == 60}
        self.assertEqual(singles["紫庐"]["over_limit_reachable_od"], 44)
        self.assertEqual(singles["繁华大道"]["over_limit_reachable_od"], 23)
        self.assertEqual(singles["合肥西站"]["unreachable_od"], 1746)
        self.assertEqual(len(routes), 67)
        for strategy in orders:
            for limit in (45, 60, 75, 180):
                series = [r for r in rows if r["strategy"] == strategy and r["limit_min"] == limit]
                self.assertEqual(len(series), 21)
                for field in ("lost_or_over_od", "mean_capped_min"):
                    self.assertTrue(np.all(np.diff([r[field] for r in series]) >= 0))
                self.assertLessEqual(series[-1]["mean_capped_min"], limit)
        curve = [r for r in rows if r["strategy"] == "betweenness" and r["limit_min"] == 60]
        self.assertEqual(curve[12]["over_to_lost_od"], 2058)
        self.assertEqual(curve[12]["lost_or_over_od"] - curve[11]["lost_or_over_od"], 4336)
        self.assertEqual([round(r["mean_capped_min"], 2) for r in curve[11:13]], [23.02, 29.79])
