"""Dự án 4: lạm phát và tăng trưởng GDP của Việt Nam (1996 - 2024), vẽ bằng seaborn."""
from functools import lru_cache

import numpy as np
import pandas as pd
import seaborn as sns
from flask import Blueprint, render_template

from .common import DATA_DIR, fig_to_b64, new_fig

bp = Blueprint("project4", __name__)


def _load():
    gdp = pd.read_csv(DATA_DIR / "vietnam_gdp_growth_1985_2024.csv")
    lp = pd.read_csv(DATA_DIR / "vietnam_inflation_1996_2024.csv")
    df = gdp.merge(lp, on="Nam", how="inner").rename(
        columns={"Tang_truong_%": "GDP", "Lam_phat_%": "LamPhat"})
    df["GiaiDoan"] = pd.cut(df["Nam"], bins=[1995, 2007, 2011, 2019, 2024],
                            labels=["1996-2007", "2008-2011", "2012-2019", "2020-2024"])
    return df


DF = _load()


def _chart_1():
    fig = new_fig(11, 5)
    ax1 = fig.subplots()
    sns.lineplot(data=DF, x="Nam", y="GDP", marker="o", color="tab:blue", ax=ax1, label="Tăng trưởng GDP (%)")
    ax1.set_xlabel("Năm"); ax1.set_ylabel("Tăng trưởng GDP (%)", color="tab:blue")
    ax2 = ax1.twinx()
    sns.lineplot(data=DF, x="Nam", y="LamPhat", marker="s", color="tab:red", ax=ax2, label="Lạm phát (%)")
    ax2.set_ylabel("Lạm phát (%)", color="tab:red"); ax2.grid(False)
    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    if ax2.get_legend():
        ax2.get_legend().remove()
    ax1.legend(h1 + h2, l1 + l2, loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=2)
    ax1.set_title("Tăng trưởng GDP và lạm phát của Việt Nam, 1996 - 2024")
    return fig


def _chart_2():
    fig = new_fig(11, 4.5)
    ax = fig.subplots()
    mau = ["tab:red" if v >= 8 else "tab:gray" for v in DF["LamPhat"]]
    sns.barplot(data=DF, x="Nam", y="LamPhat", hue="Nam", palette=dict(zip(DF["Nam"], mau)),
                legend=False, ax=ax)
    ax.axhline(0, color="black", lw=0.8)
    ax.set_xlabel("Năm"); ax.set_ylabel("Lạm phát (%)")
    ax.set_title("Lạm phát theo năm (đỏ: từ 8% trở lên)")
    ax.tick_params(axis="x", rotation=60)
    return fig


def _chart_3():
    fig = new_fig(8, 5.5)
    ax = fig.subplots()
    sns.scatterplot(data=DF, x="GDP", y="LamPhat", hue="GiaiDoan", s=90, ax=ax)
    sns.regplot(data=DF, x="GDP", y="LamPhat", scatter=False, ci=95, color="black",
                line_kws={"lw": 1.5}, ax=ax)
    for _, r in DF[DF["Nam"].isin([2000, 2008, 2011, 2012, 2020, 2021])].iterrows():
        ax.annotate(str(int(r["Nam"])), (r["GDP"], r["LamPhat"]), xytext=(5, 5), textcoords="offset points")
    ax.set_xlabel("Tăng trưởng GDP (%)"); ax.set_ylabel("Lạm phát (%)")
    ax.set_title("Lạm phát và tăng trưởng GDP (mỗi điểm là một năm)")
    return fig


def _chart_4():
    tb = (DF.groupby("GiaiDoan", observed=True)[["GDP", "LamPhat"]].mean().reset_index()
          .melt(id_vars="GiaiDoan", var_name="Chỉ tiêu", value_name="Trung bình (%)"))
    tb["Chỉ tiêu"] = tb["Chỉ tiêu"].map({"GDP": "Tăng trưởng GDP", "LamPhat": "Lạm phát"})
    fig = new_fig(8, 4.5)
    ax = fig.subplots()
    sns.barplot(data=tb, x="GiaiDoan", y="Trung bình (%)", hue="Chỉ tiêu", ax=ax)
    for c in ax.containers:
        ax.bar_label(c, fmt="%.1f", padding=2)
    ax.set_ylim(0, tb["Trung bình (%)"].max() * 1.15)
    ax.set_xlabel("Giai đoạn")
    ax.set_title("Tăng trưởng GDP và lạm phát trung bình theo giai đoạn")
    return fig


def _chart_5():
    lag = pd.DataFrame({
        "GDP năm t": DF["GDP"], "Lạm phát năm t": DF["LamPhat"],
        "GDP năm t+1": DF["GDP"].shift(-1), "Lạm phát năm t+1": DF["LamPhat"].shift(-1),
    })
    fig = new_fig(6.5, 5)
    ax = fig.subplots()
    sns.heatmap(lag.corr(), annot=True, fmt=".2f", cmap="coolwarm", vmin=-1, vmax=1, square=True, ax=ax)
    ax.set_title("Ma trận tương quan (Pearson)")
    return fig


@lru_cache(maxsize=1)
def charts():
    """Vẽ 5 biểu đồ một lần duy nhất rồi giữ trong bộ nhớ."""
    items = [
        ("Biểu đồ 1: GDP và lạm phát theo năm", _chart_1),
        ("Biểu đồ 2: lạm phát theo từng năm", _chart_2),
        ("Biểu đồ 3: quan hệ giữa tăng trưởng GDP và lạm phát", _chart_3),
        ("Biểu đồ 4: trung bình theo giai đoạn", _chart_4),
        ("Biểu đồ 5: ma trận tương quan (cùng năm và trễ 1 năm)", _chart_5),
    ]
    out = []
    with sns.axes_style("whitegrid"), sns.plotting_context("notebook"):
        for title, fn in items:
            out.append({"title": title, "img": fig_to_b64(fn())})
    return out


def stats():
    d = DF
    def pick(idx, cols):
        r = d.loc[idx, cols]
        return {k: (int(v) if k == "Nam" else float(v)) for k, v in r.items()}
    corr_period = [(str(g), x["GDP"].corr(x["LamPhat"]), len(x))
                   for g, x in d.groupby("GiaiDoan", observed=True)]
    return {
        "n": len(d), "year_min": int(d["Nam"].min()), "year_max": int(d["Nam"].max()),
        "describe": d[["GDP", "LamPhat"]].describe().round(2).to_html(classes="tbl", border=0),
        "infl_max": pick(d["LamPhat"].idxmax(), ["Nam", "LamPhat", "GDP"]),
        "infl_min": pick(d["LamPhat"].idxmin(), ["Nam", "LamPhat", "GDP"]),
        "gdp_min": pick(d["GDP"].idxmin(), ["Nam", "GDP", "LamPhat"]),
        "gdp_max": pick(d["GDP"].idxmax(), ["Nam", "GDP", "LamPhat"]),
        "pearson": d["GDP"].corr(d["LamPhat"]),
        "spearman": d["GDP"].corr(d["LamPhat"], method="spearman"),
        "corr_period": corr_period,
    }


@bp.route("/")
def index():
    return render_template("project4/index.html", charts=charts(), s=stats())
