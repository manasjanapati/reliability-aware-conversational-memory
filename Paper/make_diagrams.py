# -*- coding: utf-8 -*-
"""Explanatory diagrams for the paper, in the same black-and-white style as the architecture figure.
Writes figures/<name>.pdf (vector, Springer) and .png (Word). Numbers come from the full run (C:\\fdm_work\\results).
Usage: python make_diagrams.py
"""
import os, json
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, FancyArrowPatch

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figures"); os.makedirs(OUT, exist_ok=True)
RES = r"C:\fdm_work\results"
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "STIXGeneral", "DejaVu Serif"],
                     "mathtext.fontset": "stix", "pdf.fonttype": 42, "ps.fonttype": 42, "font.size": 8})
SHADE = "#E6E6E6"; FS, LS = 6.6, 5.8

def canvas(w, h, xlim, ylim):
    fig, ax = plt.subplots(figsize=(w, h)); ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.axis("off"); ax.set_aspect("equal")
    return fig, ax

def box(ax, x, y, text, w, h, shaded=False, dashed=False, fs=FS, lw=0.8):
    ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, facecolor=SHADE if shaded else "white", edgecolor="black",
                           lw=1.0 if shaded else lw, ls="--" if dashed else "-", zorder=2))
    ax.text(x, y, text, ha="center", va="center", fontsize=fs, zorder=3, linespacing=1.25)
    return dict(x=x, y=y, w=w, h=h)

def diamond(ax, x, y, text, w, h, shaded=False):
    ax.add_patch(Polygon([(x - w / 2, y), (x, y + h / 2), (x + w / 2, y), (x, y - h / 2)], closed=True,
                         facecolor=SHADE if shaded else "white", edgecolor="black", lw=1.0 if shaded else 0.8, zorder=2))
    ax.text(x, y, text, ha="center", va="center", fontsize=FS, zorder=3, linespacing=1.2)
    return dict(x=x, y=y, w=w, h=h)

def arrow(ax, p, q, dashed=False):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=7, lw=0.7, color="black",
                                 ls="--" if dashed else "-", shrinkA=0, shrinkB=0, zorder=4))

def label(ax, x, y, text, ha="center", va="center", italic=False, fs=LS):
    ax.text(x, y, text, ha=ha, va=va, fontsize=fs, style="italic" if italic else "normal", zorder=5)

R = lambda b: (b["x"] + b["w"] / 2, b["y"]); L = lambda b: (b["x"] - b["w"] / 2, b["y"])
T = lambda b: (b["x"], b["y"] + b["h"] / 2); B = lambda b: (b["x"], b["y"] - b["h"] / 2)

def save(fig, name):
    fig.savefig(os.path.join(OUT, name + ".pdf"), bbox_inches="tight", pad_inches=0.02)
    fig.savefig(os.path.join(OUT, name + ".png"), dpi=400, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig); print("wrote", name)

# ------------------------------------------------------------------ 1. staged conflict detection with run counts
def detector():
    k = json.load(open(os.path.join(RES, "phase_06_conflicts", "key_numbers.json")))["main run pairs by stage"]
    rel = pd.read_csv(os.path.join(RES, "phase_06_conflicts", "main_run_relations.csv")).drop(columns="bench").sum()
    total = sum(k.values())
    assert total == int(rel.sum()), (total, rel.sum())
    fig = plt.figure(figsize=(7.0, 2.35))
    ax = fig.add_axes([0.0, 0.0, 0.66, 1.0]); ax.set_xlim(0, 12.6); ax.set_ylim(0, 4.6); ax.axis("off"); ax.set_aspect("equal")
    W, H = 2.65, 1.25
    inp = box(ax, 1.4, 2.3, f"candidate pairs\n{total:,}\nsame subject; same slot\nor cosine $\\geq$ 0.85", W, 1.6)
    s1 = box(ax, 4.5, 2.3, "stage 1: rules\nexact duplicates,\nmulti-valued additions,\ncompleted states", W, 1.6)
    s2 = box(ax, 7.75, 2.3, "stage 2: NLI\n(DeBERTa-v3, MNLI)\nentailment and neutral\non compatible slots", W, 1.6)
    s3 = box(ax, 11.0, 2.3, "stage 3: LLM\n(Qwen3-4B) adjudicates\nsingle-valued slots and\nlikely contradictions", W, 1.6, shaded=False)
    for a, b, t in [(inp, s1, ""), (s1, s2, f"{total - k['rule']:,}"), (s2, s3, f"{k['llm']:,}")]:
        arrow(ax, R(a), L(b))
        if t: label(ax, (R(a)[0] + L(b)[0]) / 2, a["y"] + 0.14, t, va="bottom")
    for s, n in [(s1, k["rule"]), (s2, k["nli"]), (s3, k["llm"])]:
        arrow(ax, B(s), (s["x"], 0.55))
        label(ax, s["x"], 0.35, f"decided: {n:,} ({n / total:.1%})", va="top", fs=FS)
    label(ax, 0.05, 4.35, "staged detector, main run (all benchmarks)", ha="left", italic=True, fs=FS)
    # relation distribution
    bx = fig.add_axes([0.74, 0.16, 0.25, 0.72])
    order = rel.sort_values()
    order = order[order > 0]
    bars = bx.barh(range(len(order)), order.values, color=["#262626" if i in ("update", "contradiction") else "#BFBFBF"
                                                          for i in order.index], edgecolor="black", lw=0.5, height=0.65)
    for b, v in zip(bars, order.values):
        bx.text(v + 250, b.get_y() + b.get_height() / 2, f"{v:,}", va="center", fontsize=5.6)
    bx.set_yticks(range(len(order))); bx.set_yticklabels(order.index, fontsize=6.6)
    bx.set_xlim(0, 21000); bx.tick_params(axis="x", labelsize=6); bx.set_xlabel("pairs", fontsize=6.6)
    for s in ("top", "right"): bx.spines[s].set_visible(False)
    bx.set_title("assigned relation", fontsize=6.8, style="italic", loc="left")
    save(fig, "detector")

# ------------------------------------------------------------------ 2. reliability-gated revision (E1) decision flow
def revision_flow():
    fig, ax = canvas(7.0, 2.9, (-0.1, 16.7), (-0.15, 6.75))
    inp = box(ax, 1.2, 3.3, "new record $n$\nlinked record $m$\nrelation $r(n,m)$\nreliability $R(n)$", 2.3, 1.5)
    d1 = diamond(ax, 4.2, 3.3, "relation\n$r(n,m)$?", 2.2, 1.5)
    d2 = diamond(ax, 7.6, 3.3, "$R(n)<\\tau_l$?", 2.2, 1.5, shaded=True)
    d3 = diamond(ax, 11.0, 3.3, "$m$ static\nand contra-\ndiction?", 2.6, 1.8)
    d4 = diamond(ax, 14.6, 3.3, "$R(n)\\geq\\tau_h$?", 2.2, 1.5, shaded=True)
    arrow(ax, R(inp), L(d1))
    arrow(ax, R(d1), L(d2)); label(ax, 5.9, 3.42, "update or\ncontradiction", va="bottom")
    arrow(ax, R(d2), L(d3)); label(ax, 9.2, 3.42, "no", va="bottom")
    arrow(ax, R(d3), L(d4)); label(ax, 12.9, 3.42, "no", va="bottom")
    BW, BH = 3.15, 1.0
    up = [(d1, "duplicate: merge into $m$\n(reactivate $m$ if restated)", "duplicate"),
          (d2, "store $n$ as disputed;\n$m$ stays active", "yes"),
          (d3, "store $n$ as disputed;\n$m$ stays active", "yes"),
          (d4, "supersede $m$ (close its\nvalidity interval); $n$ active", "yes")]
    for d, text, lab in up:
        b = box(ax, d["x"], 5.9, text, BW, BH, shaded=(d is d4))
        arrow(ax, T(d), B(b)); label(ax, d["x"] + 0.12, 4.7, lab, ha="left")
    down = [(d1, "completed state: retire $m$\nadditional, conditional,\nunrelated: add $n$", "other"),
            (d4, "mark $m$ and $n$ uncertain\n(answers hedge)", "no")]
    for d, text, lab in down:
        b = box(ax, d["x"], 0.65, text, BW + 0.2, 1.2)
        arrow(ax, B(d), T(b)); label(ax, d["x"] + 0.12, 1.85, lab, ha="left")
    for y, t in [(1.35, "$\\tau_h = 0.9$, $\\tau_l = 0.2$ (tuned on development users)"),
                 (0.95, "B4 newest-wins: always supersede $m$"),
                 (0.55, "B7 REAL-style: supersede if certainty $\\geq$ 0.6")]:
        label(ax, 6.3, y, t, ha="left", fs=FS)
    ax.add_patch(Rectangle((6.3, 0.05), 0.32, 0.22, facecolor=SHADE, edgecolor="black", lw=0.8))
    label(ax, 6.75, 0.16, "decisions that use the calibrated $R(n)$", ha="left", fs=FS)
    save(fig, "revision_flow")

# ------------------------------------------------------------------ 3. memory timeline: validity intervals and query time
def timeline():
    fig, ax = plt.subplots(figsize=(7.0, 2.25))
    ax.set_xlim(-3.3, 10.6); ax.set_ylim(-0.95, 4.0); ax.axis("off")
    sessions = [0, 2, 4, 6, 8]
    ax.plot([0, 10], [0, 0], color="black", lw=0.7)
    for i, s in enumerate(sessions):
        ax.plot([s, s], [-0.08, 0.08], color="black", lw=0.7)
        ax.text(s, -0.25, f"session {i + 1}", ha="center", va="top", fontsize=FS)
    ax.annotate("", xy=(10.3, 0), xytext=(10, 0), arrowprops=dict(arrowstyle="-|>", lw=0.7, color="black"))
    ax.text(10.35, 0, "time", va="center", fontsize=FS, style="italic")
    rows = [(3.2, "residence = Bengaluru (user)", [(0, 4, "active", "white", ""), (4, 10, "superseded (past)", "#BFBFBF", "////")]),
            (2.3, "residence = Chennai (user)", [(4, 10, "active, $R=0.93$", "white", "")]),
            (1.4, "career = engineer (assistant)", [(2, 10, "disputed, $R=0.15$", "white", "....")]),
            (0.5, "trip to Goa (user)", [(6, 8, "active", "white", ""), (8, 10, "retired", "#E6E6E6", "")])]
    for y, name, segs in rows:
        ax.text(-0.25, y, name, ha="right", va="center", fontsize=FS)
        for a, b, t, fc, hat in segs:
            ax.add_patch(Rectangle((a, y - 0.27), b - a, 0.54, facecolor=fc, hatch=hat, edgecolor="black", lw=0.7))
            ax.text((a + b) / 2, y, t, ha="center", va="center", fontsize=LS + 0.3,
                    bbox=dict(facecolor="white", edgecolor="none", pad=0.6) if hat else None)
    ax.text(4.12, 2.75, "update with $R(n)\\geq\\tau_h$: Bengaluru superseded at session 3", fontsize=LS, va="center")
    for x in (9.3, 3.0):
        ax.plot([x, x], [-0.05, 3.6], color="black", ls="--", lw=0.6)
    ax.text(9.25, -0.55, "current-state query: active records only (Chennai)", ha="right", va="top", fontsize=LS)
    ax.text(3.05, 3.75, "historical query (about session 2): superseded record admitted, tagged past", ha="left", va="center", fontsize=LS)
    ax.text(9.35, 3.75, "now", ha="left", va="center", fontsize=LS, style="italic")
    save(fig, "timeline")

if __name__ == "__main__":
    detector(); revision_flow(); timeline()
