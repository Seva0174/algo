# Advanced Algorithms – Minimum Set Cover Problem

Master DSC/MLDM project, 2026–2027: algorithms for the **unicost Minimum Set Cover
Problem** and an experimental study of their running time and solution quality.
The report is `rapport.pdf` (at the root of the submitted archive).

## Group

* Vsevolod Giovanni CINQUE
* Jughurta MEHENNI
* Mohamed-Amine BENKACEM
* Jayden TAN
* Yuhsaku NAKAI

## Requirements

* **Python 3.9 or newer.** The algorithms (`setcover/`) use only the standard library:
  nothing to install. Our experiments were run with Python 3.12.
* **Pillow**, only to redraw the charts of the report (`experiments/final/`):
  `python3 -m pip install pillow` (or the `python3-pil` package on Ubuntu/Debian).
* **make**, optional: every command below has a `make` shortcut (`make` alone lists them).

Every command is run from the root of the project.

## Algorithms

| Name (`-a ...`) | Method | Exact |
|---|---|---|
| `bruteforce` | brute force, combinations by increasing size | yes |
| `bnb` | Branch & Bound | yes |
| `bnb-greedy` | Branch & Bound starting from the greedy solution | yes |
| `dynamicprogramming` | top-down dynamic programming with memoization | yes |
| `greedy` | greedy (largest number of uncovered elements) | no |
| `greedy-random` | randomized greedy (α = 0.2, 10 constructions per run) | no |
| `local-search` | local search starting from the greedy solution | no |
| `sa` | simulated annealing | no |

`example` is only a template for writing a new algorithm.

## Quick start

```bash
python3 -m unittest discover -s tests                 # make test: the 36 tests must pass
python3 -m setcover list                              # make list: algorithms and benchmarks
python3 -m setcover solve -a greedy STS9 --show       # make exemple: solve, verify, time
python3 -m setcover solve -a bnb E.1 -t 120           # time limit of 120 s
python3 -m setcover solve -a sa CLR10 --seed 3        # randomized algorithm, seed 3
make solve ALGO=bnb INST=E.1                          # same thing with make
```

An instance is given by its name (`E.1`, `CLR10`, `CYC6`, `STS27`), a whole family
(`E`, `CLR`, `CYC`, `STS`) or a file path. `solve` prints the size of the cover, the
time and the gap to the reference value; `--show` also prints the chosen subsets.

Random instances and small campaigns:

```bash
python3 -m setcover generate -n 20 -m 30 -p 0.15 --count 5 -o generated/essai
python3 -m setcover bench -a greedy -a bnb generated/essai -t 60 -o results/essai.csv
python3 -m setcover analyze results/essai.csv         # means, std, SVG charts
```

## Reproducing the results of the report

```bash
python3 experiments/final/analyze.py                  # make analyse: tables and charts from the CSV (seconds)
python3 experiments/final/tune_greedy_random.py       # make reglage: tuning table of greedy-random (~15 s)
sh experiments/final/run.sh                           # make campagne: rerun the whole campaign (~1 h 20 on 5 cores)
```

The CSV files used in the report are in `experiments/final/raw/`; the tables are written
to `experiments/final/summary.md` and the charts to `experiments/final/charts/`.

## Layout

```
setcover/            common framework (Python package) + algorithms
  algorithms/        one file per algorithm, plus base.py and example.py
tests/               unit tests
USPC-instances/      the 26 unicost benchmark instances (E, CLR, CYC, STS)
generated/final/     the 165 random instances of the final campaign
experiments/final/   campaign scripts, raw CSV results, summary and charts
doc/                 project brief, group description, notes on the algorithms
DOCUMENTATION.md     full documentation of the framework
Makefile             shortcuts for the commands above
```

To add an algorithm, copy `setcover/algorithms/example.py`, write its `solve` method and
import it in `setcover/algorithms/__init__.py`. See [DOCUMENTATION.md](DOCUMENTATION.md),
section 5.
