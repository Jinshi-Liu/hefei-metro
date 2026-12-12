"""用分时需求给实验一的单站中断情景加权；固定正常出行需求，保留原等权对照。"""
import networkx as nx
import numpy as np

from .build_network import GRAPH_FILE
from .time_threshold import MAIN_LIMIT
from .transfer_ablation import MetroAblation


def loss_profiles(stations):
    metro = MetroAblation(nx.read_graphml(GRAPH_FILE))
    if sorted(stations) != metro.stations:
        raise ValueError('客流矩阵与实验一站名不匹配')
    lookup = {s: i for i, s in enumerate(stations)}
    order = np.array([lookup[s] for s in metro.stations])
    a, b = (order[k] for k in metro.od)
    base = metro.distances()
    names = sorted(metro.transfer_edges)
    extra = np.stack([metro.distances([s]) - base for s in names])
    if np.isnan(extra).any() or np.any(extra < 0):
        raise ValueError('中断造成异常时间增量')
    return a, b, names, extra


def weighted_rows(profiles, trips, hours, scenario):
    a, b, names, extra = profiles
    # 实验一用双向平均区间耗时，故同一无序站对先合并两个方向的出发量。
    weights = trips[:, a, b] + trips[:, b, a]
    weights = np.vstack((weights.sum(axis=0), weights))
    totals = weights.sum(axis=1)
    if np.any(totals <= 0) or not np.isfinite(weights).all() or np.any(weights < 0):
        raise ValueError('无效的出行权重')
    capped = np.minimum(extra, MAIN_LIMIT)
    equal = capped.mean(axis=1)
    means = (weights @ capped.T) / totals[:, None]
    lost = weights @ np.isinf(extra).T
    detour = weights @ ((extra > 0) & np.isfinite(extra)).T
    over = weights @ ((extra > MAIN_LIMIT) & np.isfinite(extra)).T
    for t, hour in enumerate(['day', *hours]):
        for rank, i in enumerate(np.argsort(-means[t], kind='stable'), 1):
            yield dict(scenario=scenario, hour=hour, station=names[i], rank=rank,
                       limit_min=MAIN_LIMIT, equal_min=equal[i], weighted_min=means[t, i],
                       total_trips=totals[t], lost_trips=lost[t, i], slower_trips=detour[t, i],
                       over_limit_trips=over[t, i], affected_pct=100*(lost[t, i]+detour[t, i])/totals[t])
