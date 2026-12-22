"""第二题：固定已有预测，仅改变事后场景阈值。运行 python threshold_sensitivity.py"""
import csv
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Patch

ROOT = Path(__file__).resolve().parent
H = 96
MODELS = ("SeasonalNaive", "AutoRidge", "NWP_OLS")
PERCENTILES = (40, 50, 60)
COLORS = ("#B95814", "#32649B", "#007B70")
SPLITS = ("test", "validation")
GROUPS = ("low", "high")
LABELS = {"test":"测试集", "validation":"验证集", "low":"小变化组", "high":"大变化组"}
OUT = ROOT / "results" / "sensitivity"


def read(path):
    with (ROOT / path).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def station():
    # 与 run_q2.py 相同，保留首次出现的时间戳，截取最后一个缺口后的连续段。
    observed = {}
    for row in read("input/station00.csv"):
        observed.setdefault(datetime.fromisoformat(row["date_time"]), float(row["lmd_totalirrad"]))
    times = sorted(observed)
    gap = timedelta(minutes=15)
    start = max((i for i in range(1, len(times)) if times[i]-times[i-1] > gap), default=0)
    times = times[start:]
    assert len(times) == 15802 and all(b-a == gap for a,b in zip(times, times[1:]))
    return times, np.array([observed[t] for t in times])


def get_windows(split, start, times, obs):
    rows = read(f"results/{split}_points.csv")
    assert len(rows) == 32*H
    changes, errors = [], []
    for k in range(32):
        i = start + k*H
        block = rows[k*H:(k+1)*H]
        d = np.mean(np.abs(obs[i:i+H] - obs[i-H:i]))
        for j,r in enumerate(block):
            assert r["origin"] == str(times[i-1]) and r["ds"] == str(times[i+j])
            assert int(r["lead"]) == j+1 and np.isclose(float(r["change"]), d, atol=1e-10, rtol=0)
        changes.append(d)
        errors.append([[float(r[m])-float(r["actual"]) for m in MODELS] for r in block])
    assert np.isfinite(errors).all()
    return np.array(changes), np.array(errors)


def evaluate():
    times, obs = station()
    train_end = int(len(times)*.60)
    test_start = train_end + int(len(times)*.20)
    train = obs[:train_end//H*H].reshape(-1,H)
    ref = np.mean(np.abs(np.diff(train,axis=0)), axis=1)
    assert len(ref) == 97
    # 只在训练期估计分位数，采用线性插值，比较时不舍入。
    cuts = np.percentile(ref, PERCENTILES, method="linear")
    original = {(r["split"],r["scene"],r["model"]):r for r in read("results/scores.csv")}
    scores = {}
    for split,start in (("test",test_start),("validation",train_end)):
        change, err = get_windows(split,start,times,obs)
        for p,cut in zip(PERCENTILES,cuts):
            low = change <= cut
            for group,mask in (("low",low),("high",~low)):
                # 对组内所有预测点汇总，RMSE 先求均方再开根。
                e = err[mask].reshape(-1,len(MODELS))
                if not len(e):
                    raise ValueError(f"{split} P{p} {group} 没有可评分窗口")
                mae = np.mean(np.abs(e),axis=0)
                rmse = np.sqrt(np.mean(e**2,axis=0))
                for k,m in enumerate(MODELS):
                    if p == 50:
                        old = original[split,group,m]
                        assert int(old["windows"]) == mask.sum()
                        np.testing.assert_allclose([mae[k],rmse[k]],
                            [float(old["mae"]),float(old["rmse"])],rtol=0,atol=1e-12)
                    scores[split,group,p,m] = dict(split=split,percentile=f"P{p}",threshold=cut,
                        scene=group,windows=int(mask.sum()),points=len(e),model=m,
                        mae=mae[k],rmse=rmse[k],mae_rank=int(1+sum(mae<mae[k])),
                        rmse_rank=int(1+sum(rmse<rmse[k])))
                print(f"{split:10} P{p} {cut:.6f} {group:4} {mask.sum():2} windows",mae,rmse)
    return scores


def plot(scores, split):
    fonts = {f.name for f in font_manager.fontManager.ttflist}
    plt.rcParams["font.family"] = next((f for f in ("Microsoft YaHei","SimHei","Noto Sans CJK SC",
        "PingFang SC","SimSun") if f in fonts),"DejaVu Sans")
    fig, axes = plt.subplots(2,2,figsize=(13.6,8.6))
    fig.subplots_adjust(left=.07,right=.98,top=.795,bottom=.125,hspace=.51,wspace=.15)
    ink = "#152F45"
    fig.text(.045,.936,LABELS[split]+"的场景阈值敏感性分析",size=21,weight="bold",color=ink)
    fig.text(.046,.885,"固定三种方法的逐点预测，按训练期辐照度变化量的分位数重新分组",size=12,color="#486073")
    fig.legend(handles=[Patch(color=c,label=m) for c,m in zip(COLORS,MODELS)],
               loc="upper right",bbox_to_anchor=(.985,.952),frameon=False,ncol=3,fontsize=11)
    for i,metric in enumerate(("mae","rmse")):
        for j,group in enumerate(GROUPS):
            ax = axes[i,j]
            ax.set_title(LABELS[group]+"    "+metric.upper(),loc="left",fontsize=14,weight="bold",color=ink,pad=10)
            for k,m in enumerate(MODELS):
                samples = [scores[split,group,p,m] for p in PERCENTILES]
                values = [v[metric] for v in samples]
                bars = ax.bar(np.arange(3)+(k-1)*.26,values,.235,color=COLORS[k])
                for b,v in zip(bars,samples):
                    ax.annotate(f"{v[metric]:.4f}", (b.get_x()+b.get_width()/2,b.get_height()),
                                xytext=(0,4),textcoords="offset points",ha="center",fontsize=9,
                                color=ink,weight="bold" if v[metric+"_rank"]==1 else "normal")
            ax.set_xticks(range(3),[f"P{p}（{v['windows']} 窗）" for p,v in zip(PERCENTILES,samples)])
            ax.set_ylim(0,ax.get_ylim()[1]*1.1)
            ax.spines[:].set_visible(False)
            ax.set_axisbelow(True)
            ax.grid(axis="y",color="#DBE4E8",linewidth=.8)
            ax.tick_params(length=0,pad=6,colors="#405868")
    thresholds = "     ".join(f"P{p} = {scores[split,'low',p,MODELS[0]]['threshold']:.4f}" for p in PERCENTILES)
    fig.text(.046,.033,thresholds+"         粗体为组内最低误差。各图纵轴范围不同，功率沿用原始尺度。",size=11,color="#405868")
    fig.savefig(OUT/f"{split}.png",dpi=165,facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    scores = evaluate()
    OUT.mkdir(parents=True,exist_ok=True)
    with (OUT/"scores.csv").open("w",encoding="utf-8-sig",newline="") as f:
        writer = csv.DictWriter(f,fieldnames=list(next(iter(scores.values()))))
        writer.writeheader()
        writer.writerows(scores.values())
    for split in SPLITS:
        plot(scores,split)
