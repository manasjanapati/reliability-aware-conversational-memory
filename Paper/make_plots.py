# -*- coding: utf-8 -*-
"""Result plots for the paper, in one grayscale research style, from the saved results of the full run
(C:\\fdm_work\\results and C:\\fdm_work\\data). Writes figures/<name>.pdf (vector, Springer) and .png (Word).
Usage: python make_plots.py
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figures"); os.makedirs(OUT, exist_ok=True)
RES = r"C:\fdm_work\results"; DATA = r"C:\fdm_work\data"
plt.rcParams.update({
    "font.family": "serif", "font.serif": ["Times New Roman", "STIXGeneral", "DejaVu Serif"],
    "mathtext.fontset": "stix", "pdf.fonttype": 42, "ps.fonttype": 42, "font.size": 8.5, "axes.titlesize": 8.5, "axes.labelsize": 8.5,
    "xtick.labelsize": 7.5, "ytick.labelsize": 7.5, "legend.fontsize": 7.5, "axes.linewidth": 0.6,
    "xtick.major.width": 0.6, "ytick.major.width": 0.6, "axes.spines.top": False, "axes.spines.right": False,
    "legend.frameon": False, "hatch.linewidth": 0.5, "axes.titleweight": "normal"})
# configuration styles: proposed system dark, baselines lighter, hatches separate them in grayscale print
STY = {"B1": ("#FFFFFF", "...."), "B3": ("#D9D9D9", ""), "B4": ("#A6A6A6", ""), "B7": ("#FFFFFF", "////"),
       "E1": ("#262626", ""), "O": ("#FFFFFF", "xxxx")}
NAMES = {"B1": "B1 no memory", "B3": "B3 raw RAG", "B4": "B4 newest-wins", "B7": "B7 REAL-style",
         "E1": "E1 proposed", "O": "O oracle"}

def read(phase, name):
    return pd.read_csv(os.path.join(RES, phase, name + ".csv"))

def save(fig, name):
    fig.savefig(os.path.join(OUT, name + ".pdf"), bbox_inches="tight", pad_inches=0.02)
    fig.savefig(os.path.join(OUT, name + ".png"), dpi=300, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig); print("wrote", name)

def panel(ax, letter):
    ax.set_title(f"({letter})", loc="left", fontsize=8.5)

def bar_labels(ax, bars, fmt="{:.2f}", dy=0.01, size=6.3):
    for b in bars:
        h = b.get_height()
        ax.text(b.get_x() + b.get_width() / 2, h + dy, fmt.format(h), ha="center", va="bottom", fontsize=size)

# ------------------------------------------------------------------ 1. main results per benchmark
def main_results():
    m = read("phase_10_final_runs", "main_results")
    benches = [("halumem", "HaluMem"), ("memconflict", "MemConflict"), ("longmemeval", "LongMemEval"),
               ("locomo", "LoCoMo"), ("memora", "Memora")]
    configs = ["B1", "B3", "B4", "B7", "E1", "O"]
    fig, axes = plt.subplots(2, 1, figsize=(7.0, 3.9), sharex=True)
    w = 0.13
    for ax, metric, ylab, letter in [(axes[0], "accuracy", "Accuracy", "a"),
                                     (axes[1], "hallucination_rate", "Hallucination rate", "b")]:
        for i, c in enumerate(configs):
            vals = [m[(m.bench == b) & (m.config == c)][metric].mean() for b, _ in benches]
            x = np.arange(len(benches)) + (i - 2.5) * w
            fc, h = STY[c]
            ax.bar(x, np.nan_to_num(vals, nan=0), w, color=fc, hatch=h, edgecolor="black", lw=0.5, label=NAMES[c])
            for xi, v in zip(x, vals):
                if np.isnan(v):
                    ax.text(xi, 0.005, "n/a", rotation=90, ha="center", va="bottom", fontsize=5)
        ax.set_xticks(np.arange(len(benches))); ax.set_xticklabels([n for _, n in benches])
        ax.set_ylabel(ylab); panel(ax, letter)
        ax.yaxis.grid(True, lw=0.3, color="#CCCCCC"); ax.set_axisbelow(True)
    axes[0].set_ylim(0, 0.9); axes[1].set_ylim(0, 0.4)
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=6, bbox_to_anchor=(0.5, 1.04), handlelength=1.4, columnspacing=1.0)
    fig.tight_layout(h_pad=0.8)
    save(fig, "main_results")

# ------------------------------------------------------------------ 2. reliability: AUROC by signal set + calibration
def reliability():
    r = read("phase_07_reliability", "reliability_by_signal_set")
    fig, axes = plt.subplots(1, 3, figsize=(7.0, 2.3), gridspec_kw={"width_ratios": [1, 1, 0.85]})
    for ax, target, title, letter in [(axes[0], "E", "Evidence support $E$ (all memories)", "a"),
                                      (axes[1], "V", "Validity $V$ (user-sourced memories)", "b")]:
        s = r[r.target == target].copy()
        s["order"] = (s.signals != "full model").astype(int)
        s = s.sort_values(["order", "AUROC"], ascending=[True, False])
        y = np.arange(len(s))[::-1]
        colors = ["#262626" if n == "full model" else "#BFBFBF" for n in s.signals]
        bars = ax.barh(y, s.AUROC, color=colors, edgecolor="black", lw=0.5, height=0.65)
        ax.set_yticks(y); ax.set_yticklabels(s.signals)
        ax.axvline(0.5, color="black", ls=":", lw=0.7)
        for b, v in zip(bars, s.AUROC):
            ax.text(v + 0.005, b.get_y() + b.get_height() / 2, f"{v:.3f}", va="center", fontsize=6.3)
        ax.set_xlim(0.45, 0.80); ax.set_xlabel("AUROC on 8 test users")
        ax.set_title(f"({letter}) {title}", loc="left", fontsize=8)
    # calibration (reliability diagram) of the calibrated E model on the test users
    a = pd.read_parquet(os.path.join(DATA, "records_full_aligned.parquet"))
    rel = pd.read_parquet(os.path.join(DATA, "reliability_full.parquet"))
    q = pd.read_parquet(os.path.join(DATA, "questions.parquet"))
    split = q.drop_duplicates("conv").set_index("conv")["split"]
    h = a[a.bench == "halumem"].copy()
    h["E"] = np.where(h.gold_idx >= 0, (h.gold_source != "interference").astype(float),
                      np.where(h.src == "assistant", 0.0, np.nan))
    h = h.dropna(subset=["E"]).merge(rel, on="rid")
    h = h[h.conv.map(split).fillna("dev") == "test"]
    edges = np.linspace(0, 1, 11)
    mids, accs, cnt = [], [], []
    for lo, hi in zip(edges[:-1], edges[1:]):
        sel = (h.R >= lo) & ((h.R < hi) if hi < 1 else (h.R <= hi))
        if sel.sum() >= 5:
            mids.append(h.R[sel].mean()); accs.append(h.E[sel].mean()); cnt.append(sel.sum())
    ax = axes[2]
    ax.plot([0, 1], [0, 1], color="black", ls="--", lw=0.7, label="perfect calibration")
    ax.plot(mids, accs, color="#262626", marker="o", ms=3.5, lw=0.9, label="calibrated $R$")
    for x, yv, c in zip(mids, accs, cnt):
        ax.text(x + 0.03, yv - 0.04, f"n={c}", ha="left", va="top", fontsize=5.5, color="#555555")
    ax.set_xlim(0, 1); ax.set_ylim(0, 1.05)
    ax.set_xlabel("Predicted reliability $R$"); ax.set_ylabel("Observed share with $E=1$")
    ax.set_title("(c) Calibration, test users", loc="left", fontsize=8)
    ax.legend(loc="upper left", fontsize=6.5)
    fig.tight_layout(w_pad=1.2)
    save(fig, "reliability")
    print("  calibration bins:", list(zip(np.round(mids, 2), np.round(accs, 2), cnt)), "n =", len(h))

# ------------------------------------------------------------------ 3. conflict detection
def conflicts():
    d = read("phase_06_conflicts", "detector_comparison").set_index("detector")
    t = read("phase_06_conflicts", "staged_detector_per_type")
    t = t[t.pairs > 0]
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.25), gridspec_kw={"width_ratios": [1.25, 1]})
    ax = axes[0]
    metrics = [("conflict detection F1 (binary)", "Binary\nconflict F1"),
               ("conflict detection accuracy (binary)", "Binary\naccuracy"),
               ("macro-F1 (4 classes)", "Macro-F1\n(4 classes)"),
               ("share of pairs sent to the LLM", "Share of pairs\nsent to LLM")]
    dets = [("nli_only", "NLI only", "#FFFFFF", "...."), ("staged", "Staged (rules, NLI, LLM)", "#A6A6A6", ""),
            ("llm_only", "LLM only", "#262626", "")]
    w = 0.25
    for i, (k, name, fc, hat) in enumerate(dets):
        x = np.arange(len(metrics)) + (i - 1) * w
        bars = ax.bar(x, [d.loc[k, m] for m, _ in metrics], w, color=fc, hatch=hat, edgecolor="black", lw=0.5, label=name)
        bar_labels(ax, bars, size=5.6)
    ax.set_xticks(np.arange(len(metrics))); ax.set_xticklabels([n for _, n in metrics])
    ax.set_ylim(0, 1.3); ax.set_ylabel("Score"); panel(ax, "a")
    ax.legend(loc="upper left", ncol=3, handlelength=1.3, columnspacing=0.8)
    ax = axes[1]
    w = 0.25
    for i, (col, fc, hat) in enumerate([("precision", "#FFFFFF", "////"), ("recall", "#BFBFBF", ""), ("F1", "#262626", "")]):
        x = np.arange(len(t)) + (i - 1) * w
        bars = ax.bar(x, t[col], w, color=fc, hatch=hat, edgecolor="black", lw=0.5, label=col)
        bar_labels(ax, bars, size=5.6)
    ax.set_xticks(np.arange(len(t))); ax.set_xticklabels(t.relation)
    ax.set_ylim(0, 1.3); ax.set_title("(b) Staged detector per relation", loc="left", fontsize=8)
    ax.legend(loc="upper right", ncol=3, handlelength=1.3)
    fig.tight_layout(w_pad=2.0)
    save(fig, "conflicts")

# ------------------------------------------------------------------ 4. revision and forgetting
def revision():
    r = read("phase_08_memory_management", "revision_and_forgetting")
    r = r[r.users == "test"].set_index("policy").loc[["E1", "E2", "B4", "B7"]]
    labels = {"E1": "E1 reliability-\ngated", "E2": "E2 without\nreliability", "B4": "B4 newest-\nwins", "B7": "B7 REAL-\nstyle"}
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.2), gridspec_kw={"width_ratios": [1.3, 1]})
    ax = axes[0]
    cols = [("update hallucination rate", "False-update rate", "#262626", ""),
            ("update accuracy", "Update accuracy", "#BFBFBF", ""),
            ("forgetting precision", "Forgetting precision", "#FFFFFF", "////")]
    w = 0.25
    for i, (c, name, fc, hat) in enumerate(cols):
        x = np.arange(len(r)) + (i - 1) * w
        bars = ax.bar(x, r[c], w, color=fc, hatch=hat, edgecolor="black", lw=0.5, label=name)
        bar_labels(ax, bars, fmt="{:.3f}", dy=0.004, size=5.4)
    ax.set_xticks(np.arange(len(r))); ax.set_xticklabels([labels[p] for p in r.index])
    ax.set_ylim(0, 0.42); ax.set_ylabel("Rate (HaluMem test users)"); panel(ax, "a")
    ax.legend(loc="upper left", ncol=3, handlelength=1.3, columnspacing=0.8)
    ax = axes[1]
    fc = ["#262626", "#BFBFBF", "#A6A6A6", "#FFFFFF"]; hat = ["", "", "", "////"]
    bars = ax.bar(np.arange(len(r)), r["supersessions"], 0.6, color=fc, hatch=hat, edgecolor="black", lw=0.5)
    bar_labels(ax, bars, fmt="{:.0f}", dy=6, size=6)
    ax.set_xticks(np.arange(len(r))); ax.set_xticklabels([labels[p] for p in r.index])
    ax.set_ylabel("Records superseded"); ax.set_ylim(0, 520)
    ax.set_title("(b) Supersessions (64 gold updates)", loc="left", fontsize=8)
    fig.tight_layout(w_pad=2.0)
    save(fig, "revision")

# ------------------------------------------------------------------ 5. ablations (RQ3, RQ4)
def ablations():
    a = read("phase_11_statistics", "ablation_tests")
    h3 = read("phase_11_statistics", "h3_tests"); h4 = read("phase_11_statistics", "h4_tests")
    fig, axes = plt.subplots(1, 3, figsize=(7.0, 2.2), gridspec_kw={"width_ratios": [2.2, 0.8, 0.8]})
    ax = axes[0]
    order = ["B4", "E2", "E4", "E5", "E7", "T3"]
    lab = {"B4": "B4\nnewest", "E2": "E2\nno $R$", "E4": "E4\nno validity", "E5": "E5\nno forget.",
           "E7": "E7\ntime decay", "T3": "T3\ncurrent"}
    acc = a[a.metric == "correct"].set_index("ablation"); hal = a[a.metric == "hallucinated"].set_index("ablation")
    e1 = acc.E1.iloc[0]
    vals = [acc.loc[k, "ablation value"] for k in order]
    x = np.arange(len(order) + 1)
    bars = ax.bar(x, [e1] + vals, 0.6, color=["#262626"] + ["#BFBFBF"] * len(order), edgecolor="black", lw=0.5)
    bar_labels(ax, bars, fmt="{:.3f}", dy=0.008, size=5.6)
    for xi, k in zip(x[1:], order):
        if acc.loc[k, "p (Holm)"] < 0.05:
            ax.text(xi, acc.loc[k, "ablation value"] + 0.06, "*", ha="center", fontsize=10)
    ax.set_xticks(x); ax.set_xticklabels(["E1\nproposed"] + [lab[k] for k in order], fontsize=6.6)
    ax.set_ylim(0, 0.7); ax.set_ylabel("Accuracy (240 questions)")
    ax.set_title("(a) Ablations; * Holm-corrected p < 0.05", loc="left", fontsize=8)
    ax = axes[1]
    names = ["E1", "E4", "T3"]; v = [h3.loc[0, "accuracy E1"], h3.loc[0, "accuracy other"], h3.loc[1, "accuracy other"]]
    bars = ax.bar(np.arange(3), v, 0.6, color=["#262626", "#BFBFBF", "#BFBFBF"], edgecolor="black", lw=0.5)
    bar_labels(ax, bars, fmt="{:.3f}", dy=0.008, size=6)
    ax.set_xticks(np.arange(3)); ax.set_xticklabels(names); ax.set_ylim(0, 0.6)
    ax.set_title("(b) RQ3: 88 temporal Qs", loc="left", fontsize=8)
    ax = axes[2]
    v = [h4.loc[0, "FAMA E1"], h4.loc[0, "FAMA other"], h4.loc[1, "FAMA other"]]
    bars = ax.bar(np.arange(3), v, 0.6, color=["#262626", "#BFBFBF", "#BFBFBF"], edgecolor="black", lw=0.5)
    bar_labels(ax, bars, fmt="{:.3f}", dy=0.005, size=6)
    ax.set_xticks(np.arange(3)); ax.set_xticklabels(["E1", "E5", "E7"]); ax.set_ylim(0, 0.32)
    ax.set_title("(c) RQ4: Memora FAMA", loc="left", fontsize=8)
    fig.tight_layout(w_pad=1.5)
    save(fig, "ablations")

# ------------------------------------------------------------------ 6. scalability and cost
def scaling_cost():
    s = read("phase_10_final_runs", "scalability")
    c = read("phase_10_final_runs", "computational_overhead")
    fig, axes = plt.subplots(1, 3, figsize=(7.0, 2.15), gridspec_kw={"width_ratios": [1, 1, 1.25]})
    tok = {"sh_6k": 6, "sh_32k": 32, "sh_64k": 64}
    s["k"] = s.category.map(tok)
    for ax, col, ylab, letter in [(axes[0], "accuracy", "Accuracy", "a"), (axes[1], "p50_search_ms", "Median search time (ms)", "b")]:
        for cfg, mk, ls in [("E1", "o", "-"), ("B4", "s", "--")]:
            d = s[s.config == cfg].sort_values("k")
            ax.plot(d.k, d[col], marker=mk, ms=3.5, ls=ls, lw=0.9, color="#262626" if cfg == "E1" else "#7F7F7F",
                    label=NAMES[cfg])
        ax.set_xticks([6, 32, 64]); ax.set_xticklabels(["6K", "32K", "64K"]); ax.set_xlabel("History length (tokens)")
        ax.set_ylabel(ylab); panel(ax, letter)
        ax.yaxis.grid(True, lw=0.3, color="#CCCCCC"); ax.set_axisbelow(True)
    axes[0].set_ylim(0.5, 1.05); axes[0].legend(loc="lower left")
    d = s[s.config == "E1"].sort_values("k")
    for (k, v, n), off, ha in zip(zip(d.k, d.p50_search_ms, d["records in memory"]), [(5, 1), (5, -8), (-5, -9)],
                                  ["left", "left", "right"]):
        axes[1].annotate(f"{n:,} records", (k, v), textcoords="offset points", xytext=off, fontsize=5.6, ha=ha)
    ax = axes[2]
    groups = {"extraction": ["extract-v2", "extract-v1"], "pair adjudication": ["adjudicate-v1"],
              "answering (all systems)": ["answer-v1", "answer-b1", "answer-oracle"],
              "judging and FAMA": ["judge-v1", "fama-v1", "coherence-v1"], "alignment": ["align-v1"]}
    vals = {g: c[c.step.isin(ks)].gpu_hours.sum() for g, ks in groups.items()}
    names = list(vals)[::-1]
    bars = ax.barh(np.arange(len(names)), [vals[n] for n in names], 0.6, edgecolor="black", lw=0.5,
                   color=["#BFBFBF" if n != "extraction" else "#262626" for n in names])
    for b, n in zip(bars, names):
        ax.text(b.get_width() + 0.08, b.get_y() + b.get_height() / 2, f"{vals[n]:.2f} h", va="center", fontsize=6.3)
    ax.set_yticks(np.arange(len(names))); ax.set_yticklabels(names)
    ax.set_xlim(0, 7); ax.set_xlabel("LLM request time (hours)")
    ax.set_title(f"(c) Cost by step, total {sum(vals.values()):.1f} h", loc="left", fontsize=8)
    fig.tight_layout(w_pad=1.5)
    save(fig, "scaling_cost")

if __name__ == "__main__":
    main_results(); reliability(); conflicts(); revision(); ablations(); scaling_cost()
