"""Summaries and charts of the M4 campaign (experiments 1, 2, 4, 5).

Run from the repository root, after experiments/m4/run.sh:
    python3 experiments/m4/analyze_m4.py
Writes experiments/m4/summary.md and the PNG charts in experiments/m4/charts/.
"""

import csv
import glob
import os
import statistics as st
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(__file__))
import charts  # noqa: E402

RAW = "experiments/m4/raw"
OUT = "experiments/m4/charts"
os.makedirs(OUT, exist_ok=True)
md = []


def load(pattern):
    rows = []
    for f in sorted(glob.glob(os.path.join(RAW, pattern))):
        rows += list(csv.DictReader(open(f)))
    for r in rows:
        r["time_s"] = float(r["time_s"]) if r["time_s"] else None
        r["cost"] = int(r["cost"]) if r["cost"] else None
        r["n"], r["m"] = int(r["n"]), int(r["m"])
        r["density"] = float(r["density"])
        stats = {}
        for kv in (r["stats"] or "").split(";"):
            if "=" in kv:
                k, v = kv.split("=", 1)
                stats[k] = float(v)
        r["st"] = stats
    return rows


def param(name, key):
    """Generator parameter read from the file name (rand_n12_m40_p0.15_s3)."""
    for part in name.split("_"):
        if part.startswith(key) and part[len(key):].replace(".", "").isdigit():
            return float(part[len(key):])
    return None


def table(header, rows):
    md.append("| " + " | ".join(header) + " |")
    md.append("|" + "---|" * len(header))
    for r in rows:
        md.append("| " + " | ".join(str(x) for x in r) + " |")
    md.append("")


# ---------------------------------------------------------------- experiment 1
EXACT = ["bruteforce", "dynamicprogramming", "bnb", "bnb-greedy"]


def scaling(rows, key, algos):
    """{algo: [(x, mean time if every run finished else None)]}, and solved counts."""
    by = defaultdict(list)
    for r in rows:
        by[(r["algorithm"], param(r["instance"], key))].append(r)
    xs = sorted({x for _, x in by})
    series, solved = {}, {}
    for a in algos:
        pts = []
        for x in xs:
            rs = by.get((a, x), [])
            ok = [r for r in rs if r["status"] == "ok"]
            solved[(a, x)] = (len(ok), len(rs))
            pts.append((x, st.mean(r["time_s"] for r in ok) if rs and len(ok) == len(rs) else None))
        series[a] = pts
    return xs, series, solved


for key, label, fname in [("m", "m (number of subsets), n = 12, density 0.15", "exp1_m"),
                          ("n", "n (universe size), m = 30, density 0.15", "exp1_n")]:
    rows = load(f"{fname}_*.csv")
    if not rows:
        continue
    xs, series, solved = scaling(rows, key, EXACT)
    charts.line_chart_log(f"{OUT}/{fname}.png", series, label, "time", (1e-4, 40), limit=20)
    md.append(f"## Experiment 1 · {fname}: mean time (s), runs solved / runs\n")
    table([key] + EXACT,
          [[f"{x:g}"] + [(f"{dict(series[a])[x]:.4f}" if dict(series[a])[x] is not None else "timeout")
                         + f" ({solved[(a, x)][0]}/{solved[(a, x)][1]})" for a in EXACT] for x in xs])

rows = load("exp1_bnb_*.csv")
if rows:
    xs, series, solved = scaling(rows, "n", ["bnb", "bnb-greedy"])
    md.append("## Experiment 1 · bnb on larger instances (n = m, density 0.05, 30 s)\n")
    by = defaultdict(list)
    for r in rows:
        by[(r["algorithm"], param(r["instance"], "n"))].append(r)
    table(["n = m", "bnb solved", "bnb median time", "bnb-greedy solved", "bnb-greedy median time"],
          [[f"{x:g}"] + sum([[f"{solved[(a, x)][0]}/{solved[(a, x)][1]}",
                              f"{st.median(r['time_s'] for r in by[(a, x)]):.2f} s"]
                             for a in ["bnb", "bnb-greedy"]], []) for x in xs])

# ---------------------------------------------------------------- experiment 2
HEUR = ["greedy", "greedy-random", "sa", "local-search"]
rows = load("exp2_*.csv")
if rows:
    fam = lambda r: r["instance"].rstrip("0123456789").rstrip(".")  # noqa: E731
    for r in rows:
        r["gap"] = (r["cost"] - int(r["known"])) / int(r["known"]) * 100 if r["cost"] else None
    md.append("## Experiment 2 · heuristics on the 26 USCP benchmarks (60 s)\n")
    md.append("Gap = (cost − reference) / reference. Mean over the instances of the family "
              "(and over the 10 seeds for greedy-random and sa).\n")
    fams = ["E", "CLR", "CYC", "STS"]
    groups, out = [], []
    for f in fams:
        vals = {}
        for a in HEUR:
            rs = [r for r in rows if fam(r) == f and r["algorithm"] == a and r["gap"] is not None]
            if not rs:
                continue
            g = [r["gap"] for r in rs]
            vals[a] = st.mean(g)
            hit = sum(1 for r in rs if r["gap"] <= 0) / len(rs) * 100
            to = sum(1 for r in rs if r["status"] == "timeout")
            out.append([f, a, len({r["instance"] for r in rs}), f"{st.mean(g):.1f} %", f"{max(g):.1f} %",
                        f"{hit:.0f} %", f"{st.median(r['time_s'] for r in rs):.3f} s", to])
        groups.append((f, vals))
    table(["family", "algorithm", "instances", "mean gap", "max gap", "runs at reference",
           "median time", "timeouts"], out)
    ymax = max(v for _, vals in groups for v in vals.values()) * 1.15
    charts.grouped_bars(f"{OUT}/exp2_gap.png", groups, HEUR, None, " %", ymax)

    # variability of the randomised heuristics: mean, std, best of 10, per instance
    md.append("### Experiment 2 · randomised heuristics, 10 seeds per instance\n")
    out = []
    for a in ["greedy-random", "sa"]:
        for inst in sorted({r["instance"] for r in rows if r["algorithm"] == a},
                           key=lambda s: (fam({"instance": s}), len(s), s)):
            cs = [r["cost"] for r in rows if r["algorithm"] == a and r["instance"] == inst and r["cost"]]
            if len(cs) < 2:
                continue
            g = [r for r in rows if r["algorithm"] == "greedy" and r["instance"] == inst]
            ref = next(r["known"] for r in rows if r["instance"] == inst)
            out.append([inst, a, ref, g[0]["cost"] if g else "", f"{st.mean(cs):.1f}",
                        f"{st.stdev(cs):.2f}", min(cs), max(cs)])
    table(["instance", "algorithm", "reference", "greedy", "mean", "std", "best", "worst"], out)

# ---------------------------------------------------------------- experiment 4
rows = load("exp4.csv")
if rows:
    by = defaultdict(list)
    for r in rows:
        by[(r["algorithm"], param(r["instance"], "p"))].append(r)
    ps = sorted({p for _, p in by})
    md.append("## Experiment 4 · effect of density (n = m = 100, 5 seeds, 30 s)\n")
    out, series, gaps = [], {"bnb": [], "bnb-greedy": []}, []
    for p in ps:
        line = [f"{p:g}"]
        for a in ["bnb", "bnb-greedy"]:
            rs = by[(a, p)]
            ok = [r for r in rs if r["status"] == "ok"]
            series[a].append((p, st.median(r["time_s"] for r in rs)))   # timeouts count as 30 s
            line += [f"{len(ok)}/{len(rs)}", f"{st.median(r['time_s'] for r in rs):.3f} s",
                     f"{st.median(r['st'].get('noeuds', 0) for r in rs):.0f}"]
        opt = {r["instance"]: r["cost"] for r in by[("bnb", p)] if r["status"] == "ok"}
        gr = {r["instance"]: r["cost"] for r in by[("greedy", p)]}
        g = [(gr[i] - opt[i]) / opt[i] * 100 for i in opt if i in gr]
        mean_opt = st.mean(opt.values()) if opt else None
        gaps.append((f"{p:g}", {"greedy": st.mean(g)} if g else {}))
        line += [f"{mean_opt:.1f}" if mean_opt else "—", f"{st.mean(g):.1f} %" if g else "—"]
        out.append(line)
    table(["density", "bnb solved", "bnb median time", "bnb median nodes", "bnb-greedy solved",
           "bnb-greedy median time", "bnb-greedy median nodes", "mean optimum", "greedy gap"], out)
    charts.line_chart_log(f"{OUT}/exp4_time.png", series, "density p (n = m = 100)", "time",
                          (0.03, 40), limit=30)
    ymax = max([v for _, d in gaps for v in d.values()] + [1]) * 1.2
    charts.grouped_bars(f"{OUT}/exp4_gap.png", gaps, ["greedy"], None, " %", ymax)

# ---------------------------------------------------------------- experiment 5
rows = load("exp5.csv")
if rows:
    md.append("## Experiment 5 · time to find the best cover vs time to prove it (60 s)\n")
    out = []
    for r in rows:
        t, tb = r["time_s"], r["st"].get("t_meilleure")
        share = (1 - tb / t) * 100 if t and tb is not None and t > 0 else None
        out.append([r["instance"], r["algorithm"], r["status"], r["cost"], f"{tb:.4f} s" if tb is not None else "",
                    f"{t:.3f} s", f"{share:.1f} %" if share is not None else "",
                    int(r["st"].get("noeuds", 0))])
    table(["instance", "algorithm", "status", "cost", "best found at", "total time",
           "share of time spent proving", "nodes"], out)
    bars = [(r["instance"], r["st"].get("t_meilleure", 0), r["time_s"]) for r in rows
            if r["algorithm"] == "bnb" and r["instance"] not in ("STS9", "STS15")]
    charts.split_bars(f"{OUT}/exp5_split.png", bars)

open("experiments/m4/summary.md", "w").write("# M4 campaign · summary\n\n" + "\n".join(md) + "\n")
print("\n".join(md))
