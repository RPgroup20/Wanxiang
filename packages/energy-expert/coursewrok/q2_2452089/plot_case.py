"""Optional figure, tested with Matplotlib 3.11.2."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
folder = Path(__file__).resolve().parent/"results"
with (folder/"case.csv").open(encoding="utf-8-sig") as f:
    case = list(csv.DictReader(f))
fig, axes = plt.subplots(2,1,figsize=(10,5.2),sharex=True,layout="constrained")
for ax, series, label in zip(axes,[
    [("actual","Observed","#102d43"),("SeasonalNaive","SeasonalNaive","#bc6118"),
     ("AutoRidge","AutoRidge","#21818d"),("NWP_OLS","NWP regression","#864493")],
    [("observed","Measured","#102d43"),("previous_obs","Previous day","#bc6118"),
     ("nwp","Forecast","#864493")]],["Power","Irradiance"]):
    for key,title,c in series:
        ax.plot([float(r[key]) for r in case],color=c,label=title,lw=2)
    ax.axvline(42,ls="--",lw=1.1,color="#a02d36")
    ax.set_ylabel(label)
    ax.legend(frameon=False,ncol=len(series),loc="lower center",bbox_to_anchor=(.5,1))
    ax.grid(axis="y",alpha=.22)
    ax.spines[["right","top"]].set_visible(False)
    ax.set_xlim(0,95)
ticks = [0, 16, 32, 42, 56, 72, 88, 95]
axes[1].set_xticks(ticks,[case[i]["ds"][11:16] for i in ticks])
axes[1].set_xlabel(case[0]["ds"][:10]+" to "+case[-1]["ds"][:10]+" (dataset time, original scales)")
fig.savefig(folder/"case.png", dpi=220)
