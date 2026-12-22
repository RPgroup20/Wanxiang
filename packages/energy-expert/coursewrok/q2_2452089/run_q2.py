"""PVOD Q2. Python 3.10+ standard library. No random sampling."""
from pathlib import Path
import csv
from datetime import datetime, timedelta
from statistics import mean, median
from math import sqrt, isclose, isfinite

HERE = Path(__file__).resolve().parent
OUT = HERE / "results"
OUT.mkdir(exist_ok=True)
H = 96
MODELS = ["SeasonalNaive", "AutoRidge", "NWP_OLS"]


def read(name):
    with (HERE/"input"/(name+".csv")).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def save(name, rows):
    with (OUT/(name+".csv")).open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def metrics(rows, model):
    err = [r[model]-r["actual"] for r in rows]
    return mean(map(abs, err)), sqrt(mean(e*e for e in err))


# Upstream cleaning: keep first occurrence, then retain last continuous segment.
by_time = {}
for r in read("station00"):
    by_time.setdefault(datetime.fromisoformat(r["date_time"]), r)
time = sorted(by_time)
dt = timedelta(minutes=15)
time = time[max([0]+[i for i in range(1,len(time)) if time[i]-time[i-1]>dt]):]
assert len(time)==15802 and all(b-a==dt for a,b in zip(time,time[1:]))
power, nwp, obs = [[float(by_time[t][c]) for t in time]
                   for c in ("power","nwp_globalirrad","lmd_totalirrad")]
tr = int(.60*len(time))
te = tr + int(.20*len(time))
assert (tr,te)==(9481,12641)


def change(i):
    # Strictly retrospective grouping, never an input to prediction.
    return mean(abs(obs[j]-obs[j-H]) for j in range(i,i+H))


ref = [change(i) for i in range(H,tr-H+1,H)]
cut = median(ref)
print("training pairs, median:",len(ref),cut)
summary, windows = [], []
for split, start, end in [("validation",tr,te), ("test",te,len(time))]:
    # Fit on the available prefix once per stage. Fixed zero intercept.
    x = nwp[:start]
    beta = sum(a*b for a,b in zip(x,power[:start]))/sum(a*a for a in x)
    print(split, "beta", beta)
    base = (read("test_comparison_forecasts") if split=="test" else
            read("validation_AutoRidge")+read("validation_SeasonalNaive"))
    baseline = {m: sorted([r for r in base if r["model"]==m],key=lambda r:r["ds"])
                for m in MODELS[:2]}
    assert all(len(v)==3072 for v in baseline.values())
    scores = {r["model"]:r for r in read("test_comparison_scores" if split=="test"
                                        else "validation_scores")}
    points, blocks = [], []
    for i in range(start,end-H+1,H):
        preds = [max(0,beta*z) for z in nwp[i:i+H]]
        d = change(i)
        group = "low" if d<=cut else "high"
        block = []
        for k in range(H):
            j = i+k
            row = dict(ds=str(time[j]), origin=str(time[i-1]), lead=k+1,
                       actual=power[j], nwp=nwp[j], observed=obs[j],
                       previous_obs=obs[j-H], change=d, scene=group)
            for m in MODELS[:2]:
                old = baseline[m][j-start]
                assert old["ds"]==row["ds"] and old["origin"]==row["origin"]
                assert int(old["lead"])==k+1 and isclose(float(old["y"]),power[j],abs_tol=1e-10)
                row[m] = float(old["y_pred"])
            assert isclose(row["SeasonalNaive"],power[j-H],abs_tol=1e-10)
            row["NWP_OLS"] = preds[k]
            assert all(isfinite(row[m]) for m in MODELS)
            block.append(row)
        points.extend(block)
        blocks.append(block)
        windows.append(dict(split=split,origin=block[0]["origin"],scene=group,change=d,
                            **{m:metrics(block,m)[0] for m in MODELS}))
    assert len(blocks)==32
    for group in ("all","low","high"):
        sample = [r for r in points if group=="all" or r["scene"]==group]
        for m in MODELS:
            mae,rmse = metrics(sample,m)
            if group=="all" and m in scores:
                for key,v in (("mae",mae),("rmse",rmse)):
                    assert isclose(v,float(scores[m][key]),abs_tol=1e-10)
            summary.append(dict(split=split,scene=group,windows=len(sample)//H,
                                points=len(sample),model=m,mae=mae,rmse=rmse))
    save(split+"_points",points)
    if split=="test":
        case = max(blocks,key=lambda b:mean(metrics(b,m)[0] for m in MODELS))
        save("case",case)
        print("case",case[0]["ds"],case[-1]["ds"],[metrics(case,m) for m in MODELS])
        print("peak mean absolute error", max(case,key=lambda r:mean(abs(r[m]-r["actual"]) for m in MODELS)))
save("scores",summary)
save("window_mae",windows)
