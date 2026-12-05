"""
用 pandas 分析 110~115 年分發標準並製圖

「分發最低標準」欄位意義：
  備N  → 正取全部報到後，一路遞補到備取第 N 名 (N 越大 = 越多人放棄 = 越不熱門/越多人被其他志願吸走)
  正取 → 只錄取到正取生，備取沒有遞補 (最熱門)
  無   → 沒有人分發 (例如原住民外加名額無人報名)

本分析以「名額類別 = 招生」(一般生) 為主；校系以「名稱」對齊，
因為同一個校系代碼在不同年份可能指向不同學系。

用法 (在專案根目錄執行)：
  venv/Scripts/python.exe entrance_analysis/analyze_entrance_standard.py [學校代碼]
"""
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 中文字型 (Windows 微軟正黑體)
plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei", "Microsoft YaHei", "SimHei", "sans-serif"]
plt.rcParams["axes.unicode_minus"] = False

# 色票：單一主色 + 文字/格線中性色
BLUE = "#257de0"
ORANGE = "#f47230"
TEXT = "#191919"
TEXT2 = "#666666"
GRID = "#e5e5e5"


def style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#bbbbbb")
    ax.tick_params(colors=TEXT2)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def parse_standard(v):
    v = str(v).strip()
    if v.startswith("備"):
        return pd.Series({"結果": "備取遞補", "備取名次": int(v[1:])})
    if v == "正取":
        return pd.Series({"結果": "僅正取", "備取名次": 0})
    return pd.Series({"結果": "無", "備取名次": np.nan})


def main(code="015"):
    base = os.path.join(ROOT, "data", "entrance-standard", code)
    out = os.path.join(base, "charts")
    os.makedirs(out, exist_ok=True)

    df = pd.read_csv(os.path.join(base, f"{code}_entrance_110-115.csv"), dtype={"校系代碼": str})
    school = df["學校名稱"].iloc[0]
    # 名稱正規化：網站有時寫「資訊工程學系(APCS組)」、有時寫「資訊工程學系APCS組」
    df["校系名稱"] = df["校系名稱"].str.replace(r"[()（）]", "", regex=True).str.strip()
    df = pd.concat([df, df["分發最低標準"].apply(parse_standard)], axis=1)

    gen = df[df["名額類別"] == "招生"].copy()
    years = sorted(gen["年份"].unique())

    # ---------- 1. 各年度總覽 ----------
    summary = gen.groupby("年份").agg(
        校系數=("校系名稱", "count"),
        備取名次_平均=("備取名次", "mean"),
        備取名次_中位數=("備取名次", "median"),
        備取名次_最大=("備取名次", "max"),
        僅正取校系數=("結果", lambda s: (s == "僅正取").sum()),
    ).round(1)
    print(f"=== {school} 一般生 (招生) 各年度總覽 ===")
    print(summary.to_string())

    # ---------- 2. 校系 × 年份 樞紐表 ----------
    pivot = gen.pivot_table(index="校系名稱", columns="年份", values="備取名次", aggfunc="first")
    full = pivot.dropna()  # 六年都有資料的校系
    print(f"\n六年皆有資料的校系：{len(full)} / {len(pivot)}")

    change = (full[years[-1]] - full[years[0]]).sort_values()
    print(f"\n=== {years[0]}→{years[-1]} 備取名次變化 (負 = 遞補變少) ===")
    print(change.to_string())

    # 其他名額類別 (原住民 / 離島) 結果分佈
    other = df[df["名額類別"] != "招生"].groupby(["年份", "名額類別", "結果"]).size().unstack(fill_value=0)
    print("\n=== 外加名額 結果分佈 ===")
    print(other.to_string())

    # 存檔
    summary.to_csv(os.path.join(base, "summary_by_year.csv"), encoding="utf-8-sig")
    pivot.to_csv(os.path.join(base, "pivot_dept_by_year.csv"), encoding="utf-8-sig")

    # ---------- 圖 1：全校中位數/平均 趨勢 ----------
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(summary.index, summary["備取名次_中位數"], color=BLUE, lw=2, marker="o", ms=8, label="中位數")
    ax.plot(summary.index, summary["備取名次_平均"], color=ORANGE, lw=2, marker="s", ms=8, label="平均")
    # 數值標籤：兩條線中較高者標在上方、較低者標在下方，避免互相重疊
    for x in summary.index:
        med, mean = summary.at[x, "備取名次_中位數"], summary.at[x, "備取名次_平均"]
        hi, lo = (mean, med) if mean >= med else (med, mean)
        ax.annotate(f"{hi:g}", (x, hi), textcoords="offset points", xytext=(0, 10), ha="center", color=TEXT, fontsize=9)
        ax.annotate(f"{lo:g}", (x, lo), textcoords="offset points", xytext=(0, -17), ha="center", color=TEXT, fontsize=9)
    style(ax)
    ax.set_xticks(years)
    ax.set_xlabel("學年度", color=TEXT2)
    ax.set_ylabel("遞補至備取第 N 名", color=TEXT2)
    ax.set_title(f"{school}　一般生分發：備取遞補名次 (全校)", color=TEXT, loc="left", fontsize=13)
    ax.legend(frameon=False, loc="lower right", ncol=2)
    ax.set_ylim(0, summary[["備取名次_平均", "備取名次_中位數"]].values.max() * 1.2)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "1_school_trend.png"), dpi=150)
    plt.close(fig)

    # ---------- 圖 2：熱度圖 (校系 × 年份) ----------
    hm = pivot.loc[pivot[years[-1]].sort_values(ascending=False, na_position="last").index]
    fig, ax = plt.subplots(figsize=(9, max(6, 0.28 * len(hm))))
    masked = np.ma.masked_invalid(hm.values)
    cmap = plt.get_cmap("Blues").copy()
    cmap.set_bad("#f3f3f3")
    im = ax.imshow(masked, aspect="auto", cmap=cmap)
    for i in range(hm.shape[0]):
        for j in range(hm.shape[1]):
            v = hm.values[i, j]
            if np.isnan(v):
                continue
            txt = "正取" if v == 0 else f"{v:g}"
            ax.text(j, i, txt, ha="center", va="center", fontsize=7.5,
                    color="white" if v > np.nanmax(hm.values) * 0.55 else TEXT)
    ax.set_xticks(range(len(years)), years)
    ax.set_yticks(range(len(hm)), hm.index, fontsize=8)
    ax.tick_params(colors=TEXT2, length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_title(f"{school}　各校系遞補至備取第 N 名 (依 {years[-1]} 年排序；灰 = 當年無此校系)",
                 color=TEXT, loc="left", fontsize=11)
    cb = fig.colorbar(im, ax=ax, shrink=0.5, pad=0.02)
    cb.outline.set_visible(False)
    cb.ax.tick_params(colors=TEXT2)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "2_heatmap_dept_year.png"), dpi=150)
    plt.close(fig)

    # ---------- 圖 3：110→115 變化最大的校系 ----------
    k = 8
    top = pd.concat([change.head(k), change.tail(k)]).drop_duplicates()
    fig, ax = plt.subplots(figsize=(9, 0.38 * len(top) + 1.2))
    colors = [BLUE if v < 0 else ORANGE for v in top.values]
    ax.barh(top.index, top.values, color=colors, height=0.65)
    for y, v in enumerate(top.values):
        ax.text(v + (2 if v >= 0 else -2), y, f"{v:+g}", va="center",
                ha="left" if v >= 0 else "right", color=TEXT, fontsize=8.5)
    ax.axvline(0, color="#999999", lw=1)
    style(ax)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.tick_params(axis="y", labelsize=9, length=0)
    ax.set_xlabel(f"備取遞補名次變化 ({years[0]} → {years[-1]})　藍 = 遞補人數減少；橘 = 遞補人數增加", color=TEXT2)
    ax.set_title(f"{school}　110→115 備取遞補名次變化最大的校系", color=TEXT, loc="left", fontsize=13)
    lim = max(abs(top.values)) * 1.2
    ax.set_xlim(-lim, lim)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "3_change_110_115.png"), dpi=150)
    plt.close(fig)

    # ---------- 圖 4：最新年度各校系排名 ----------
    latest = gen[gen["年份"] == years[-1]].set_index("校系名稱")["備取名次"].dropna().sort_values()
    fig, ax = plt.subplots(figsize=(9, max(6, 0.24 * len(latest))))
    ax.barh(latest.index, latest.values, color=BLUE, height=0.65)
    for y, v in enumerate(latest.values):
        ax.text(v + 1.5, y, "僅正取" if v == 0 else f"{v:g}", va="center", color=TEXT, fontsize=7.5)
    style(ax)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.tick_params(axis="y", labelsize=8, length=0)
    ax.set_xlabel("遞補至備取第 N 名 (需搭配招生名額解讀)", color=TEXT2)
    ax.set_title(f"{school}　{years[-1]} 年各校系分發標準", color=TEXT, loc="left", fontsize=13)
    fig.tight_layout()
    fig.savefig(os.path.join(out, f"4_ranking_{years[-1]}.png"), dpi=150)
    plt.close(fig)

    print(f"\n圖表已輸出至 {out}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "015")
