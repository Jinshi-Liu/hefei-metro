"""实验一补充：在每一对 OD 上对额外时间封顶，再求全体均值。"""
import json

import networkx as nx
import numpy as np

from .build_network import GRAPH_FILE
from .transfer_ablation import OUTPUT, MetroAblation, write_table

LIMITS = (45, 60, 75, 180)
MAIN_LIMIT = 60


def capped_metrics(extra, limit, previous=None):
    """extra 为相对正常最短时间的增量，正无穷表示失联。恰好达上限仍在预算内。"""
    if not np.isfinite(limit) or limit <= 0 or np.isnan(extra).any() or (extra < 0).any():
        raise ValueError("上限须为正且有限，时间增量须非负")
    lost = np.isposinf(extra)
    over = (~lost) & (extra > limit)
    return dict(
        limit_min=limit,
        od_pairs=extra.size,
        unreachable_od=int(lost.sum()),
        over_limit_reachable_od=int(over.sum()),
        lost_or_over_od=int((lost | over).sum()),
        over_to_lost_od=(int((np.isfinite(previous) & (previous > limit) & lost).sum())
                         if previous is not None else None),
        mean_capped_min=float(np.minimum(extra, limit).mean()),
    )


def analyze_thresholds(metro, orders):
    base = metro.distances()
    if not np.isfinite(base).all():
        raise ValueError("要求正常网络全部可达")
    rows, routes = [], []

    def record(strategy, closed, previous=None):
        after = metro.distances(closed)
        extra = after - base
        reachable = np.isfinite(after)
        mean = float(extra[reachable].mean()) if reachable.any() else None
        for limit in LIMITS:
            rows.append(dict(strategy=strategy, k=len(closed), station=closed[-1] if closed else "",
                             mean_added_reachable_min=mean, **capped_metrics(extra, limit, previous)))
        if strategy == "single":
            for i in np.flatnonzero(reachable & (extra > MAIN_LIMIT)):
                a, b = metro.od[0][i], metro.od[1][i]
                routes.append(dict(station=closed[0], origin=metro.stations[a],
                                   destination=metro.stations[b], baseline_min=base[i],
                                   after_min=after[i], added_min=extra[i], capped_min=MAIN_LIMIT))
        return extra

    for station in sorted(metro.transfer_edges):
        record("single", [station])
    for strategy, order in orders.items():
        if len(order) != len(metro.transfer_edges) or set(order) != set(metro.transfer_edges):
            raise ValueError("固定中断顺序与线网不匹配，请先运行 src.transfer_ablation")
        previous = None
        for k in range(len(order) + 1):
            previous = record(strategy, order[:k], previous)
    return rows, routes


def main():
    summary = json.loads((OUTPUT / "summary.json").read_text(encoding="utf-8"))
    metro = MetroAblation(nx.read_graphml(GRAPH_FILE))
    rows, routes = analyze_thresholds(metro, summary["fixed_orders"])
    write_table(OUTPUT / "time_threshold.csv", rows)
    write_table(OUTPUT / "long_detours.csv", routes)
    print(f"{len(rows)} threshold comparisons, {len(routes)} single-station long detours")


if __name__ == "__main__":
    main()
