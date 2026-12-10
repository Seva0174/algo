"""Tables and charts for the 5-minute talk.

Run from the repository root, after experiments/final/run.sh:
    python3 experiments/final/analyze.py
Writes experiments/final/summary.md and the PNG charts in experiments/final/charts/.
Timeouts count as unsolved; a mean time is only given when every run of a point finished.
"""

import csv
import glob
import os
import statistics as st
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(__file__))
import charts  # noqa: E402

RAW = "experiments/final/raw"
LIMIT = 120             # time limit of every run, in seconds (same value as in run.sh)
OUT = "experiments/final/charts"
os.makedirs(OUT, exist_ok=True)
md = []


def load(*patterns):
    rows = []
    for pat in patterns:
        for f in sorted(glob.glob(pat)):
            rows += list(csv.DictReader(open(f)))
    for r in rows:
        r["time_s"] = float(r["time_s"]) if r["time_s"] else None
        r["cost"] = int(r["cost"]) if r["cost"] else None
        r["stats_d"] = {k: float(v) for k, v in
                        (kv.split("=", 1) for kv in (r["stats"] or "").split(";") if "=" in kv)}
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


def sd(xs):
    return st.stdev(xs) if len(xs) > 1 else 0.0


EXACT = ["bruteforce", "dynamicprogramming", "bnb", "bnb-greedy"]
HEUR = ["greedy", "greedy-random", "sa", "local-search"]

# ------------------------------------------------- part 3: exact methods, random instances
series = {
    "m": (load(f"{RAW}/series_m_bruteforce.csv", f"{RAW}/series_m_dynamicprogramming.csv",
               f"{RAW}/series_m_bnb.csv", f"{RAW}/series_m_bnb-greedy.csv"),
          "m (number of subsets) · n = 12, density 0.15"),
    "n": (load(f"{RAW}/series_n_*.csv"), "n (number of elements) · m = 30, density 0.15"),
    "p": (load(f"{RAW}/series_d_*.csv"), "density · n = 12, m = 24"),
}
optimum = {}            # instance -> proven optimum (from any exact run that finished)
for key, (rows, label) in series.items():
    by = defaultdict(list)
    for r in rows:
        by[(r["algorithm"], param(r["instance"], key))].append(r)
        if r["status"] == "ok":
            optimum[r["instance"]] = r["cost"]
    xs = sorted({x for _, x in by})
    pts, out = {}, []
    for a in EXACT:
        pts[a] = []
        for x in xs:
            rs = by[(a, x)]
            ok = [r for r in rs if r["status"] == "ok"]
            pts[a].append((x, st.mean(r["time_s"] for r in ok) if rs and len(ok) == len(rs) else None))
    for x in xs:
        line = [f"{x:g}"]
        for a in EXACT:
            rs = by[(a, x)]
            ok = [r for r in rs if r["status"] == "ok"]
            t = dict(pts[a])[x]
            line.append((f"{t:.4f} s" if t is not None else "—") + f" ({len(ok)}/{len(rs)})")
        opts = [optimum[r["instance"]] for r in by[("bnb", x)] if r["instance"] in optimum]
        line.append(f"{st.mean(opts):.1f}" if opts else "—")
        out.append(line)
    md.append(f"## Part 3 · exact methods, series {key}: mean time, runs solved in {LIMIT} s\n")
    table([key] + EXACT + ["mean optimum"], out)
    charts.line_chart_log(f"{OUT}/exact_{key}.png", pts, label, "time", (1e-4, 1000), limit=LIMIT,
                          w=1000, h=760)

# bnb and bnb-greedy on n = m = 100 when the density varies
# (timeouts count as LIMIT s in the median)
rows = load(f"{RAW}/density100_*.csv")
by = defaultdict(list)
for r in rows:
    by[(r["algorithm"], param(r["instance"], "p"))].append(r)
ps = sorted({p for _, p in by})
BNBS = ["bnb", "bnb-greedy"]
out, pts = [], {"bnb": [], "bnb-greedy": []}
for p in ps:
    line = [f"{p:g}"]
    for a in BNBS:
        rs = by[(a, p)]
        ok = [r for r in rs if r["status"] == "ok"]
        med = st.median(r["time_s"] for r in rs)
        pts[a].append((p, med))
        line += [f"{len(ok)}/{len(rs)}", f"{med:.3f} s",
                 f"{st.median(r['stats_d'].get('noeuds', 0) for r in rs):.0f}"]
    opt = {r["instance"]: r["cost"] for r in by[("bnb", p)] if r["status"] == "ok"}
    gr = {r["instance"]: r["cost"] for r in by[("greedy", p)]}
    g = [(gr[i] - opt[i]) / opt[i] * 100 for i in opt if i in gr]
    line += [f"{st.mean(opt.values()):.1f}" if opt else "—", f"{st.mean(g):.1f} %" if g else "—"]
    out.append(line)
md.append(f"## Part 3 · bnb and bnb-greedy at n = m = 100 when the density varies ({LIMIT} s)\n")
table(["density", "bnb solved", "bnb median time", "bnb median nodes",
       "bnb-greedy solved", "bnb-greedy median time", "bnb-greedy median nodes",
       "mean optimum", "greedy gap"], out)
charts.line_chart_log(f"{OUT}/bnb_density100.png", pts, "density · n = m = 100", "time",
                      (0.05, 1000), limit=LIMIT, w=1000, h=760, xticks=[0.03, 0.08, 0.12, 0.2, 0.3, 0.5])

# ------------------------------------------------- part 4: heuristics, random instances
groups, errs, times, md_rows = [], [], defaultdict(list), []
for key, name in [("m", "series m"), ("n", "series n"), ("d", "series density")]:
    rs = load(f"{RAW}/heur_series_{key}_*.csv")
    vals, e = {}, {}
    for a in HEUR:
        g = [(r["cost"] - optimum[r["instance"]]) / optimum[r["instance"]] * 100
             for r in rs if r["algorithm"] == a and r["cost"] and r["instance"] in optimum]
        missing = sum(1 for r in rs if r["algorithm"] == a and r["instance"] not in optimum)
        at_opt = sum(1 for x in g if x <= 0) / len(g) * 100
        vals[a], e[a] = st.mean(g), sd(g)
        ts = [r["time_s"] for r in rs if r["algorithm"] == a]
        times[a] += ts
        md_rows.append([name, a, len(g), f"{st.mean(g):.2f} %", f"{sd(g):.2f}", f"{max(g):.1f} %",
                        f"{at_opt:.0f} %", f"{st.median(ts) * 1000:.2f} ms", missing])
    groups.append((name, vals))
    errs.append(e)
md.append("## Part 4 · heuristics on the random instances: gap to the proven optimum\n")
md.append("Mean and standard deviation over the instances of the series (5 seeds per point) "
          "and, for greedy-random and sa, over the 10 runs per instance.\n")
table(["series", "algorithm", "runs", "mean gap", "std", "max gap", "runs at optimum",
       "median time", "runs without proven optimum"], md_rows)
table(["algorithm", "median time", "max time"],
      [[a, f"{st.median(times[a]) * 1000:.2f} ms", f"{max(times[a]):.3f} s"] for a in HEUR])
ymax = max(v + errs[i][a] for i, (_, vals) in enumerate(groups) for a, v in vals.items()) * 1.1
charts.grouped_bars(f"{OUT}/heur_random.png", groups, HEUR, None, " %", ymax, err=errs, h=640)

# ------------------------------------------------- part 6: exact methods, benchmarks
REF = {}
rows2 = load(f"{RAW}/heur_bench_*.csv")
for r in rows2:
    REF[r["instance"]] = (int(r["known"]), r["known_status"], int(r["n"]), int(r["m"]),
                          float(r["density"]))
ORDER = ["E.1", "E.2", "E.3", "E.4", "E.5", "CLR10", "CLR11", "CLR12", "CLR13",
         "CYC6", "CYC7", "CYC8", "CYC9", "CYC10", "CYC11", "STS9", "STS15", "STS27", "STS45",
         "STS81", "STS135", "STS243", "STS405", "STS729", "STS1215", "STS2187"]
fam = lambda s: s.rstrip("0123456789").rstrip(".")  # noqa: E731

md.append("## Part 5 · the benchmark families\n")
out = []
for f in ["E", "CLR", "CYC", "STS"]:
    ins = [i for i in ORDER if fam(i) == f]
    ns = [REF[i][2] for i in ins]
    ms = [REF[i][3] for i in ins]
    ds = [REF[i][4] * 100 for i in ins]
    nopt = sum(1 for i in ins if REF[i][1] == "optimal")
    out.append([f, len(ins), f"{min(ns)}–{max(ns)}", f"{min(ms)}–{max(ms)}",
                f"{min(ds):.2g}–{max(ds):.2g} %", f"{nopt} optimal, {len(ins) - nopt} bks"])
table(["family", "instances", "n", "m", "density", "reference"], out)

rows = load(f"{RAW}/bench_*.csv")
res = {(r["instance"], r["algorithm"]): r for r in rows}
greedy = {r["instance"]: r["cost"] for r in rows2 if r["algorithm"] == "greedy"}
md.append(f"## Part 6 · exact methods on the 26 benchmarks ({LIMIT} s)\n")
md.append("— = not run (too large: counted as a timeout). bnb gives its best cover on timeout.\n")
out = []
for i in ORDER:
    line = [i, f"{REF[i][0]} ({REF[i][1]})"]
    for a in ["bruteforce", "dynamicprogramming", "bnb", "bnb-greedy"]:
        r = res.get((i, a))
        if r is None:
            line.append("—")
        elif r["status"] == "ok":
            line.append(f"{r['cost']} in {r['time_s']:.2f} s")
        else:
            line.append(f"timeout ({r['cost']})" if r["cost"] else "timeout")
    line.append(greedy.get(i, ""))
    out.append(line)
table(["instance", "reference", "bruteforce", "dynamicprogramming", "bnb", "bnb-greedy", "greedy"],
      out)

# ------------------------------------------------- part 7: heuristics, benchmarks
for r in rows2:
    r["gap"] = (r["cost"] - int(r["known"])) / int(r["known"]) * 100 if r["cost"] else None
GROUPS = [("E", lambda i: fam(i) == "E"),
          ("STS ≤ 243", lambda i: fam(i) == "STS" and REF[i][1] == "optimal"),
          ("STS ≥ 405", lambda i: fam(i) == "STS" and REF[i][1] == "bks"),
          ("CLR", lambda i: fam(i) == "CLR"),
          ("CYC", lambda i: fam(i) == "CYC")]
groups, errs, out = [], [], []
for name, sel in GROUPS:
    vals, e = {}, {}
    for a in HEUR:
        rs = [r for r in rows2 if r["algorithm"] == a and sel(r["instance"]) and r["gap"] is not None]
        g = [r["gap"] for r in rs]
        vals[a], e[a] = st.mean(g), sd(g)
        hit = sum(1 for x in g if x <= 0) / len(g) * 100
        to = sum(1 for r in rs if r["status"] == "timeout")
        out.append([name, a, len({r["instance"] for r in rs}), f"{st.mean(g):.1f} %", f"{sd(g):.1f}",
                    f"{hit:.0f} %", f"{st.median(r['time_s'] for r in rs):.3f} s",
                    f"{max(r['time_s'] for r in rs):.1f} s", to])
    groups.append((name, vals))
    errs.append(e)
md.append(f"## Part 7 · heuristics on the 26 benchmarks ({LIMIT} s, 10 seeds for greedy-random and sa)\n")
md.append("E and STS ≤ 243: gap to the proven optimum. STS ≥ 405, CLR, CYC: gap to the best known "
          "solution (bks).\n")
table(["group", "algorithm", "instances", "mean gap", "std", "runs at reference", "median time",
       "max time", "timeouts"], out)
md.append("Median time over the 26 instances:\n")
table(["algorithm", "median time", "max time"],
      [[a, f"{st.median(r['time_s'] for r in rows2 if r['algorithm'] == a):.3f} s",
        f"{max(r['time_s'] for r in rows2 if r['algorithm'] == a):.1f} s"] for a in HEUR])
ymax = max(v + errs[i][a] for i, (_, vals) in enumerate(groups) for a, v in vals.items()) * 1.08
charts.grouped_bars(f"{OUT}/heur_bench.png", groups, HEUR, None, " %", ymax, err=errs, h=640,
                    dividers=[2],
                    panels=[(0, "PROVEN OPTIMUM"), (2, "BEST KNOWN (BKS)")])

# ------------------------------------------------- part 6b: inside bnb (time to find vs to prove)
rows = load(f"{RAW}/proof_bnb.csv")
md.append(f"## Part 6 · bnb: time to find the best cover vs time to prove it ({LIMIT} s)\n")
out = []
for r in rows:
    t, tb = r["time_s"], r["stats_d"].get("t_meilleure")
    share = (1 - tb / t) * 100 if t and tb is not None and t > 0 else None
    out.append([r["instance"], r["algorithm"], r["status"], r["cost"],
                f"{tb:.4f} s" if tb is not None else "", f"{t:.3f} s",
                f"{share:.1f} %" if share is not None else "", int(r["stats_d"].get("noeuds", 0))])
table(["instance", "algorithm", "status", "cost", "best found at", "total time",
       "share of time spent proving", "nodes"], out)
charts.split_bars(f"{OUT}/bnb_proof.png",
                  [(r["instance"], r["stats_d"].get("t_meilleure", 0), r["time_s"]) for r in rows
                   if r["algorithm"] == "bnb" and r["instance"] not in ("STS9", "STS15")])

open("experiments/final/summary.md", "w").write("# Final campaign · summary\n\n" + "\n".join(md) + "\n")
print("\n".join(md))
