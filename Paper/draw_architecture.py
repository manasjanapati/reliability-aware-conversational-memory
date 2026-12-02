# -*- coding: utf-8 -*-
"""Draw the framework architecture as fig_framework.png (Word/IEEE version and preview).
Same layout and coordinates (cm) as fig_architecture.tikz, which is used in the Springer LaTeX version.
Usage: python draw_architecture.py
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch

plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "STIXGeneral", "DejaVu Serif"],
                     "mathtext.fontset": "stix", "pdf.fonttype": 42, "ps.fonttype": 42})
HERE = os.path.dirname(os.path.abspath(__file__))
FS, LS = 6.4, 5.6            # box text and label font sizes (pt)
SHADE = "#E6E6E6"
BW, BH = 2.85, 1.45          # block width and height (cm)

fig, ax = plt.subplots(figsize=(16.8 / 2.54 * 1.0, 9.0 / 2.54 * 1.0))
ax.set_xlim(-0.1, 16.7); ax.set_ylim(-0.85, 8.15); ax.axis("off")
ax.set_aspect("equal")

def box(x, y, text, w=BW, h=BH, shaded=False, dashed=False, lw=0.8, fs=FS):
    ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, fill=True, facecolor=SHADE if shaded else "white",
                           edgecolor="black", lw=1.0 if shaded else lw, ls="--" if dashed else "-", zorder=2))
    ax.text(x, y, text, ha="center", va="center", fontsize=fs, zorder=3, linespacing=1.25)
    return dict(x=x, y=y, w=w, h=h)

def arrow(p, q, dashed=False):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=7, lw=0.7, color="black",
                                 ls="--" if dashed else "-", shrinkA=0, shrinkB=0, zorder=4))

def label(x, y, text, ha="center", va="bottom", italic=False):
    ax.text(x, y, text, ha=ha, va=va, fontsize=LS, style="italic" if italic else "normal", zorder=5)

def right(b): return (b["x"] + b["w"] / 2, b["y"])
def left(b): return (b["x"] - b["w"] / 2, b["y"])
def top(b): return (b["x"], b["y"] + b["h"] / 2)
def bottom(b): return (b["x"], b["y"] - b["h"] / 2)

def chain(blocks, labels):
    for a, b, t in zip(blocks, blocks[1:], labels):
        arrow(right(a), left(b))
        if t:
            label((right(a)[0] + left(b)[0]) / 2, a["y"] + 0.05, t)

# bands
for y in (4.6, 2.05):
    ax.plot([0, 16.6], [y, y], ls="--", lw=0.6, color="black")
label(0.05, 7.55, "offline (development users only)", ha="left", va="center", italic=True)
label(0.05, 6.6, "write path (after each session)", ha="left", va="center", italic=True)
label(0.05, 1.75, "read path (for each query)", ha="left", va="center", italic=True)

# offline training
trn = box(11.8, 7.55, "labels $E$, $V$ from HaluMem gold memories;\nuser-grouped 4-fold CV, isotonic calibration",
          w=6.0, h=0.9, dashed=True)

# write path
ses = box(1.6, 5.6, "session $s_t$\nuser and\nassistant turns")
ext = box(5.0, 5.6, "extraction\n(Qwen3-4B)\nslot, value, op,\ncertainty, source")
cd = box(8.4, 5.6, "conflict detection\nrules, NLI, LLM\nrelation $r(n,m)$")
rel = box(11.8, 5.6, "reliability model\n$R(n)=\\hat{P}(E{=}1\\,|\\,\\mathbf{x}_n)$\n$S, C, O, \\tau_v, N, K$", shaded=True)
rev = box(15.2, 5.6, "gated revision\n$\\tau_h=0.9$, $\\tau_l=0.2$\nsupersede, dispute,\nuncertain, merge", shaded=True)
chain([ses, ext, cd, rel, rev], ["$s_t$", "$n$", "$r$", "$R(n)$"])
arrow(bottom(trn), top(rel), dashed=True)
label(11.9, 6.6, "fitted model", ha="left", va="center")

# memory store
ax.add_patch(Rectangle((0.15, 2.2), 16.3, 2.15, fill=False, edgecolor="black", lw=0.8, zorder=1))
label(0.3, 4.2, "memory store $\\mathcal{M}$ (per record: slot, value, $R$, validity interval, status, provenance)",
      ha="left", va="center")
SW, SH = 2.75, 0.8
dis = box(2.2, 3.35, "disputed / uncertain\n(low $R$)", w=SW, h=SH)
act = box(6.3, 3.35, "active\n(current state)", w=SW, h=SH)
sup = box(10.4, 3.35, "superseded\n(kept as past)", w=SW, h=SH)
ret = box(14.5, 3.35, "retired\n(completed state)", w=SW, h=SH)
arrow(right(dis), left(act)); label(4.25, 3.4, "restated")
arrow(right(act), left(sup)); label(8.35, 3.4, "$R(n)\\geq\\tau_h$")
yb = 3.35 - SH / 2 - 0.3
ax.plot([6.3, 6.3, 14.5], [3.35 - SH / 2, yb, yb], lw=0.7, color="black", zorder=4)
arrow((14.5, yb), bottom(ret))
label(10.4, yb - 0.05, "completed state reported", va="top")
arrow(bottom(rev), (15.2, 4.35)); label(15.3, 4.75, "writes", ha="left", va="center")
arrow((8.4, 4.35), bottom(cd), dashed=True); label(8.5, 4.7, "candidates $m$", ha="left", va="center")

# read path
qry = box(1.6, 0.8, "query $q$\nasked at time $t$")
scp = box(5.0, 0.8, "temporal scope\ncurrent, historical,\nunspecified")
hyb = box(8.4, 0.8, "hybrid retrieval\n$\\lambda\\cos(e_q,e_m)$\n$+\\,(1-\\lambda)\\,\\mathrm{BM25}$")
rnk = box(11.8, 0.8, "rerank and filter\n$\\times\\,R(m)^{\\beta}\\cdot v(m,t)$\ntop 8 records", shaded=True)
ans = box(15.2, 0.8, "reader (Qwen3-4B)\nanswer or abstain\npast / unconfirmed tags")
chain([qry, scp, hyb, rnk, ans], ["$q,t$", "", "", ""])
arrow((8.4, 2.2), top(hyb)); label(8.5, 1.8, "records", ha="left", va="center")
arrow(bottom(ans), (15.2, -0.35))
label(16.5, -0.42, "$\\hat{y}$ scored by rules, Gemma-3-4B judge and FAMA", ha="right", va="top")

# legend
ax.add_patch(Rectangle((0.15, -0.68), 0.4, 0.26, facecolor=SHADE, edgecolor="black", lw=0.8))
label(0.7, -0.55, "shaded: contributions of this work", ha="left", va="center")

os.makedirs(os.path.join(HERE, "figures"), exist_ok=True)
for ext, kw in [("pdf", {}), ("png", {"dpi": 400})]:
    fig.savefig(os.path.join(HERE, "figures", "framework." + ext), bbox_inches="tight", pad_inches=0.03, **kw)
print("wrote", os.path.join(HERE, "figures", "framework.pdf"))
