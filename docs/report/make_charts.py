"""从实验结果生成 Markdown 的配图。运行位置不限。"""
import csv
from pathlib import Path
import shutil

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
import numpy as np
import pymupdf

HERE = Path(__file__).resolve().parent
OUT = HERE / "figures"
RESULTS = HERE.parents[1] / "results"
BLUE, TEAL, RED, INK = "#124F86", "#00847B", "#C7522B", "#17334E"


def rows(name):
    with (RESULTS / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def axes(height=3.55):
    fig, ax = plt.subplots(figsize=(9, height))
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#DCE5EE", lw=.8)
    ax.tick_params(length=0, pad=7)
    return fig, ax


def save(fig, ax, name, ncol=2):
    ax.legend(loc="lower center", bbox_to_anchor=(.5, 1.02), frameon=False, ncol=ncol)
    fig.savefig(OUT / (name + ".png"), dpi=210, bbox_inches="tight", pad_inches=.12)
    plt.close(fig)


def charts():
    plt.rcParams.update({"font.family": ["Microsoft YaHei", "DejaVu Sans"], "font.size": 12,
                         "text.color": INK, "axes.labelcolor": INK, "xtick.color": INK,
                         "ytick.color": INK, "axes.edgecolor": "#C8D6E4",
                         "axes.spines.top": False, "axes.spines.right": False})
    detours = rows("transfer_ablation/long_detours.csv")
    pairs = [("塘西河公园", "滨湖医院"), ("大学城北", "翡翠公园")]
    examples = [next(r for r in detours if {r["origin"],r["destination"]} == set(pair)) for pair in pairs]
    fig, ax = axes(2.45)
    ax.grid(False)
    left = np.zeros(2)
    for key, label, color in [("baseline_min", "正常耗时", BLUE), ("added_min", "额外绕行", RED)]:
        values = np.array([float(r[key]) for r in examples])
        ax.barh([0,1], values, height=.54, left=left, label=label, color=color)
        for i, v in enumerate(values):
            ax.text(left[i]+v/2, i, f"{v:g}", color="white", ha="center", va="center", weight="bold")
        left += values
    for i, v in enumerate(left):
        ax.text(v+1, i, f"{v:g} 分", va="center", weight="bold")
    ax.set(xticks=[], yticks=[0,1], yticklabels=[" → ".join(p) for p in pairs], xlim=(0,88), ylim=(1.6,-.6))
    save(fig, ax, "detours")

    data = rows("dynamic_demand/rolling_checks.csv")
    fig, ax = axes(3.6)
    for key, label, color, marker in [("actual","实报",BLUE,"o"), ("model","历史星期比例法",TEAL,"s"),
                                        ("last_week","上周同期法",RED,"^")]:
        ax.plot([float(r[key])/10000 for r in data], label=label, lw=1.6, ms=4.5, marker=marker, color=color)
    ticks = list(range(0,len(data),4))
    ax.set(xticks=ticks, xticklabels=[data[i]["target"][5:].replace("-","/") for i in ticks],
           ylabel="八线合计（万人次）", xlim=(-.45,len(data)-.55))
    save(fig, ax, "backtest",3)

    data = rows("dynamic_demand/station_adjustment.csv")
    fig, ax = axes(3.25)
    ax.grid(False)
    ax.grid(axis="x",color="#DAE4ED")
    ax.set(yticks=range(5), yticklabels=[r["station"] for r in data], ylim=(4.6,-.6),
           xlim=(0,7), xlabel="日进站量（万人次）")
    for i, row in enumerate(data):
        ax.plot([float(row[k])/10000 for k in ("baseline_entries","holiday_median")], [i,i],
                color="#BACEDC", lw=2.5)
    for key, color, label, marker in [("baseline_entries",BLUE,"原估计","s"),
                                     ("forecast_entries",TEAL,"修正估计","o"),
                                     ("holiday_median",RED,"假日参考","^")]:
        ax.scatter([float(r[key])/10000 for r in data],range(5), c=color,s=75,label=label,marker=marker,zorder=3)
    save(fig, ax, "hubs",3)

    data = rows("dynamic_demand/edge_load.csv")
    fig, ax = axes(3.15)
    for a, b, color, marker in [("大东门","四牌楼",BLUE,"o"), ("四牌楼","大东门",RED,"s")]:
        values = {r["start_hour"]:float(r["estimated_load"]) for r in data
                  if (r["from_station"],r["to_station"]) == (a,b)}
        x = np.arange(6,24)
        y = [values[f"{h:02}:00"] for h in x]
        ax.plot(x,y,color=color,marker=marker,lw=2,ms=5,label=a+" → "+b)
        ax.fill_between(x,0,y,color=color,alpha=.055)
    ax.set(xticks=x[::2],xticklabels=[f"{h:02}:00" for h in x[::2]],
           xlim=(6,23),ylim=(0,10500),ylabel="估计行程数（趟）")
    save(fig, ax, "direction")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name in ("network", "cover-network", "rank-comparison", "detour", "closure-curves", "night-coverage",
                 "night-three-lines", "weighted-comparison", "dynamic-ranking"):
        with pymupdf.open(HERE.parent/"ustcbeamer-2.2.2"/"figures"/"report"/(name+".pdf")) as doc:
            doc[0].get_pixmap(dpi=200,alpha=(name=="cover-network")).save(OUT/(name+".png"))
    shutil.copyfile(RESULTS/"transfer_ablation"/"single_station.png",OUT/"single.png")
    charts()
