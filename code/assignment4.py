"""ECO346 Assignment 4 - FA24-BED-043  (food insecurity, PSLM 2019-20)
Run from the repository root:  python code/assignment4.py
"""
import io
import urllib.request
from pathlib import Path

import geopandas as gpd
import mapclassify as mc
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import ListedColormap, Normalize
from matplotlib.patches import Patch

BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
N = 43                                  # last three digits of FA24-BED-043
K = ((N - 1) % 126) + 1                 # focus district = k-th row of the codes file
PROJ = "+proj=aea +lat_1=24 +lat_2=36 +lat_0=30 +lon_0=69 +datum=WGS84 +units=m"
PROJ_TEXT = "Albers equal-area conic (std. parallels 24N, 36N; central meridian 69E)"
SOURCE = "Source: PSLM 2019-20 (Pakistan Bureau of Statistics), FIES module; household weights applied"
FIG = Path(__file__).resolve().parents[1] / "figures"
FIG.mkdir(exist_ok=True)
plt.rcParams.update({"font.size": 9})
GREY = "#c9c9c9"
PAL5 = ["#ffffb2", "#fecc5c", "#fd8d3c", "#f03b20", "#bd0026"]    # same palette on both maps

# ---------------- load (straight from the course repository) ----------------
hh = pd.read_csv(BASE + "pslm_hh_subset.csv")
codes = pd.read_csv(BASE + "geo/pslm2019_district_codes.csv")
gbytes = urllib.request.urlopen(BASE + "geo/pak_districts_pslm2019.gpkg").read()
geo = gpd.read_file(io.BytesIO(gbytes))

focus_code = int(codes.iloc[K - 1]["dist_code"])
focus_name = codes.iloc[K - 1]["pslm_name"].title()
print(f"N={N}  k={K}  focus district: {focus_name} (dist_code {focus_code})")

# ---------------- Question 1 ----------------
hh = hh[hh["fies_raw"].notna()].copy()                    # missing FIES dropped everywhere
hh["insecure"] = (hh["fies_raw"] >= 4).astype(int)        # food insecure = 4 or more of 8 items
hh["w_ins"] = hh["hhweight"] * hh["insecure"]

d = hh.groupby("dist_code").agg(w_ins=("w_ins", "sum"), w=("hhweight", "sum"),
                                n_valid=("hhid", "size"))
d["share"] = 100 * d["w_ins"] / d["w"]
d = d.join(codes.set_index("dist_code")[["pslm_name", "n_households"]])
d["small"] = d["n_households"] < 50                       # 'households' = rows in the codes file
dist_code_df = d.reset_index()

geo = geo.merge(dist_code_df[["dist_code", "share", "n_households", "n_valid", "small"]],
                on="dist_code", how="left")
print("\nQ1")
print("districts with a share:", d["share"].notna().sum(), "| map units in file:", len(geo))
print("districts with n_households < 50:", int(d["small"].sum()),
      "| with n_valid < 50:", int((d["n_valid"] < 50).sum()))
print("smallest n:", d.sort_values("n_households").head(6)[["pslm_name", "n_households", "n_valid", "share"]])
print("share range:", d["share"].min().round(1), "-", d["share"].max().round(1),
      "| mean of district shares", d["share"].mean().round(1))

# ---------------- Question 2: two classifications ----------------
vals = d["share"].to_numpy()
q5 = mc.Quantiles(vals, k=5)
j5 = mc.FisherJenks(vals, k=5)
print("\nQ2  upper class breaks (%)")
print("quantiles:  ", np.round(q5.bins, 1))
print("Fisher-Jenks:", np.round(j5.bins, 1))
print("class sizes quantile:", q5.counts, "| Jenks:", j5.counts)
cls_q = pd.Series(q5.yb, index=d.index)
cls_j = pd.Series(j5.yb, index=d.index)
print("districts that change class between methods:", int((cls_q != cls_j).sum()))

geo = geo.to_crs(PROJ)
geo["cls_q"] = geo["dist_code"].map(cls_q)
geo["cls_j"] = geo["dist_code"].map(cls_j)

def labels(bins, lo):
    edges = [lo] + list(bins)
    return [f"{edges[i]:.1f} to {edges[i+1]:.1f}" for i in range(5)]

def classed_map(ax, col, bins, title):
    geo[geo["share"].isna()].plot(ax=ax, color=GREY, edgecolor="white", lw=0.3)
    s = geo[geo["share"].notna()]
    s.plot(ax=ax, column=col, cmap=ListedColormap(PAL5), edgecolor="white", lw=0.3,
           categorical=True, legend=False)
    s[s["small"]].plot(ax=ax, facecolor="none", edgecolor="black", lw=0.4, hatch="/////")
    ax.set_title(title, fontsize=10)
    ax.set_axis_off()
    handles = [Patch(facecolor=PAL5[i], label=l) for i, l in enumerate(labels(bins, d["share"].min()))]
    handles += [Patch(facecolor=GREY, label="Not surveyed"),
                Patch(facecolor="white", edgecolor="black", hatch="/////", label="Fewer than 50 households")]
    ax.legend(handles=handles, title="% of households\nfood insecure", loc="upper center",
              bbox_to_anchor=(0.5, 0.0), ncol=3, frameon=False, fontsize=8, title_fontsize=8)
    for nm in ["Azad Jammu and Kashmir", "Gilgit-Baltistan"]:
        r = geo[geo["district"] == nm].geometry.iloc[0].representative_point()
        ax.text(r.x, r.y, "not surveyed", fontsize=7, ha="center", style="italic")

fig, axes = plt.subplots(1, 2, figsize=(13, 7.5))
classed_map(axes[0], "cls_q", q5.bins, "Quantile breaks (5 classes)")
classed_map(axes[1], "cls_j", j5.bins, "Fisher-Jenks breaks (5 classes)")
fig.suptitle("Food-insecure households by district, Pakistan, PSLM 2019-20\n"
             "Food insecure = FIES raw score of 4 or more out of 8", fontsize=12)
fig.text(0.5, -0.02, SOURCE + ". Projection: " + PROJ_TEXT + ".", ha="center", fontsize=7.5)
save = lambda f, n: (f.savefig(FIG / f"{n}.svg", bbox_inches="tight"), plt.close(f))
save(fig, "fig1_district_maps")

# ---------------- Question 3: provinces ----------------
pnames = {1: "Khyber Pakhtunkhwa", 2: "Punjab (incl. Islamabad)", 3: "Sindh", 4: "Balochistan"}
p = hh.groupby("prov_code").agg(w_ins=("w_ins", "sum"), w=("hhweight", "sum"))
p["share"] = 100 * p["w_ins"] / p["w"]
print("\nQ3 provincial shares (1 decimal)\n", p["share"].round(1).rename(index=pnames))

prov_geo = geo[geo["pslm_prov"].notna()].dissolve(by="pslm_prov")      # Islamabad sits in prov 2
prov_geo["share"] = p["share"]
lo, hi = d["share"].min(), d["share"].max()                             # one common scale
norm, cmap = Normalize(lo, hi), plt.get_cmap("YlOrRd")

fig, axes = plt.subplots(1, 2, figsize=(13, 7.5))
for ax, gdf, ttl in [(axes[0], geo[geo["share"].notna()], "District shares (126 districts)"),
                     (axes[1], prov_geo, "Provincial shares (4 provinces)")]:
    geo[geo["share"].isna()].plot(ax=ax, color=GREY, edgecolor="white", lw=0.3)
    gdf.plot(ax=ax, column="share", cmap=cmap, norm=norm, edgecolor="white", lw=0.3)
    ax.set_title(ttl, fontsize=10); ax.set_axis_off()
axes[1].legend(handles=[Patch(facecolor=GREY, label="Not surveyed")], loc="upper center", bbox_to_anchor=(0.5, 0.0), frameon=False)
for pc, row in prov_geo.iterrows():
    pt = row.geometry.representative_point()
    axes[1].text(pt.x, pt.y, f"{row['share']:.1f}%", ha="center", fontsize=9, weight="bold")
sm = plt.cm.ScalarMappable(norm=norm, cmap=cmap)
cb = fig.colorbar(sm, ax=axes, orientation="horizontal", fraction=0.04, pad=0.03, shrink=0.5)
cb.set_label("% of households food insecure (same scale on both maps)")
fig.suptitle("Food-insecure households: districts vs provinces, Pakistan, PSLM 2019-20", fontsize=12)
fig.text(0.5, -0.04, SOURCE + ". Projection: " + PROJ_TEXT + ".", ha="center", fontsize=7.5)
save(fig, "fig2_province_vs_district")

pmap = hh.drop_duplicates("dist_code").set_index("dist_code")["prov_code"]
d["prov_code"] = pmap
d["prov_share"] = d["prov_code"].map(p["share"])
d["gap"] = d["share"] - d["prov_share"]
print("\nDistricts furthest from their province share (n_households >= 50):")
print(d[d["n_households"] >= 50].assign(prov=lambda x: x.prov_code.map(pnames))
      .reindex(d["gap"].abs().sort_values(ascending=False).index).dropna(subset=["share"])
      [lambda x: x.n_households >= 50].head(8)[["pslm_name", "prov", "share", "prov_share", "gap", "n_households"]].round(1))
print("within-province min/max district share:")
print(d.groupby("prov_code")["share"].agg(["min", "max", "std"]).round(1).rename(index=pnames))

# ---------------- Question 4: focus district ----------------
row = d.loc[focus_code]
rank_low = int(d["share"].rank(method="min")[focus_code])
print(f"\nQ4 {focus_name}: share {row.share:.1f}% | n households {int(row.n_households)} "
      f"(valid FIES {int(row.n_valid)}) | rank {rank_low} of {len(d)} (1 = lowest)")
print("class under quantile:", int(cls_q[focus_code]) + 1, "| under Jenks:", int(cls_j[focus_code]) + 1)

# 95% CI with households clustered in PSUs (ratio estimator, linearised variance)
def ci(g):
    pr = g["w_ins"].sum() / g["hhweight"].sum()
    z = g["hhweight"] * (g["insecure"] - pr)
    zc = z.groupby(g["psu"]).sum()
    m = len(zc)
    var = m / (m - 1) * (zc ** 2).sum() / g["hhweight"].sum() ** 2 if m > 1 else np.nan
    return pd.Series({"se": 100 * np.sqrt(var), "n_psu": m})
se = hh.groupby("dist_code").apply(ci, include_groups=False)
d = d.join(se)
d["lo"], d["hi"] = d["share"] - 1.96 * d["se"], d["share"] + 1.96 * d["se"]
d["half"] = 1.96 * d["se"]
f = d.loc[focus_code]
print(f"95% CI for {focus_name}: {f.lo:.1f} to {f.hi:.1f}  (+/- {f.half:.1f} points, {int(f.n_psu)} PSUs)")
print("median half-width all districts:", d["half"].median().round(1),
      "| districts with half-width > 10 pts:", int((d["half"] > 10).sum()),
      "| < 50 hh:", d[d.small]["half"].round(1).tolist())

# ---------------- Question 5: critique + redesign ----------------
bins_j = j5.bins
spans = ((d["lo"] <= np.r_[0, bins_j[:-1]][cls_j.values]) |
         (d["hi"] > bins_j[cls_j.values])).sum()
print("\nQ5  districts whose 95% CI crosses a Jenks class boundary:", int(spans), "of", len(d))
w_by_cls = hh.assign(cj=hh["dist_code"].map(cls_j)).groupby("cj")["hhweight"].sum()
area = geo.dropna(subset=["cls_j"]).assign(a=lambda x: x.geometry.area).groupby("cls_j")["a"].sum()
print("share of surveyed area vs share of households, by Jenks class:")
print(pd.DataFrame({"area_%": 100 * area / area.sum(), "households_%": 100 * w_by_cls / w_by_cls.sum()}).round(1))

dd = d.sort_values("share").reset_index()
dd["prov"] = dd["prov_code"].map(pnames)
cols = {"Khyber Pakhtunkhwa": "#0072B2", "Punjab (incl. Islamabad)": "#009E73",
        "Sindh": "#D55E00", "Balochistan": "#CC79A7"}
fig, ax = plt.subplots(figsize=(8, 15))
for i, r in dd.iterrows():
    ax.plot([max(r["lo"], 0), min(r["hi"], 100)], [i, i], color=cols[r["prov"]], lw=1.2, alpha=0.6)
ax.scatter(dd["share"], dd.index, s=np.clip(dd["n_households"] / 6, 8, 120), c=dd["prov"].map(cols),
           edgecolor="white", lw=0.4, zorder=3)
small = dd[dd["small"]]
ax.scatter(small["share"], small.index, s=60, facecolor="none", edgecolor="black", lw=1.2, zorder=4)
fi = dd.index[dd["dist_code"] == focus_code][0]
ax.annotate(focus_name, (dd.loc[fi, "share"], fi), xytext=(10, 18), textcoords="offset points",
            arrowprops=dict(arrowstyle="-", lw=0.8), fontsize=9, weight="bold")
ax.set_yticks(dd.index, dd["pslm_name"].str.title(), fontsize=5.5)
ax.axvline(p["w_ins"].sum() / p["w"].sum() * 100, color="grey", ls=":", lw=1)
ax.set_xlabel("% of households food insecure (dot = estimate, line = 95% confidence interval)")
ax.set_title("Food insecurity in 126 districts with uncertainty, PSLM 2019-20\n"
             "Dot size = households surveyed; black ring = fewer than 50 households; dotted line = national",
             fontsize=9)
ax.legend(handles=[Patch(color=c, label=k) for k, c in cols.items()], loc="lower right", frameon=False)
ax.spines[["top", "right"]].set_visible(False)
fig.text(0.5, 0.075, SOURCE + ".", ha="center", fontsize=7)
save(fig, "fig3_redesign_dotplot")
