"""
05_early_signals.py
-------------------
Which early chart signal best predicts whether a Top 40 hit lasts?
Reproduces every number in Tables A6 and A8 of analysis/FINDINGS.md from the
CSVs committed in this repository.

  - Correlation of early rank with total weeks on chart
  - AUC: how well a signal picks out songs that reach 26+ weeks
    (0.50 = coin flip, 1.00 = perfect)
  - Week-8 retention ratio by fifth, with a 95% range from resampling artists
  - Share of hits whose run ends at exactly 20 weeks (Billboard's removal rule)

CORRECTION, December 26, 2026: these songs were chosen because they reached the Top 40 at some point,
which hides low debuts that went nowhere. The debut numbers below are too low for that reason.
Use 07_fair_debut_test.py for the debut.

Run:  python3 scripts/05_early_signals.py
No third-party libraries required.
"""

import csv
import os
import random
import statistics
from collections import defaultdict

PROC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "processed")
FIRST, LAST = 2018, 2024      # later debut years have not finished charting
LONG_RUN = 26
RESAMPLES = 1000


def load(name):
    with open(os.path.join(PROC, name), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def corr(x, y):
    mx, my = statistics.mean(x), statistics.mean(y)
    top = sum((a - mx) * (b - my) for a, b in zip(x, y))
    return top / (sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y)) ** 0.5


def auc(scores, lasted):
    """Chance that a lasting song scores higher than a short-lived one."""
    yes = [s for s, l in zip(scores, lasted) if l]
    no = [s for s, l in zip(scores, lasted) if not l]
    return sum((a > b) + 0.5 * (a == b) for a in yes for b in no) / (len(yes) * len(no))


def long_share(songs):
    return 100 * sum(s["weeks"] >= LONG_RUN for s in songs) / len(songs)


def fifths(songs):
    ordered = sorted(songs, key=lambda s: s["ratio"])
    n = len(ordered)
    return [ordered[i * n // 5:(i + 1) * n // 5] for i in range(5)]


def main():
    summary = load("song_summary.csv")
    hits = [s for s in summary if s["reached_top40"] == "1"]
    recent = {(s["title"], s["performer"]): s for s in hits
              if FIRST <= int(s["debut_year"]) <= LAST}

    ranks = defaultdict(list)
    for r in load("chart_weeks_tableau.csv"):
        key = (r["title"], r["performer"])
        if key in recent:
            ranks[key].append((r["chart_week"], int(r["rank"])))

    songs = []
    for key, s in recent.items():
        run = [rank for _, rank in sorted(ranks[key])]
        if len(run) >= 8:
            songs.append({"run": run, "weeks": int(s["total_weeks_on_chart"]),
                          "ratio": run[7] / min(run[:4]), "artist": s["primary_artist"]})

    print(f"All Top 40 hits debuting {FIRST}-{LAST}: n = {len(recent):,}")
    print("  debut rank vs total weeks: r = %+.2f" % corr(
        [int(s["debut_rank"]) for s in recent.values()],
        [int(s["total_weeks_on_chart"]) for s in recent.values()]))

    lasted = [s["weeks"] >= LONG_RUN for s in songs]
    print(f"\nHits that lasted 8+ weeks: n = {len(songs):,}")
    print("  signal            r with run   AUC for 26+ weeks")
    for week in (1, 2, 4, 6, 8):
        rank = [s["run"][week - 1] for s in songs]
        print("  rank at week %d       %+.3f        %.2f" % (
            week, corr(rank, [s["weeks"] for s in songs]), auc([-r for r in rank], lasted)))
    print("  retention ratio      %+.3f        %.2f" % (
        corr([s["ratio"] for s in songs], [s["weeks"] for s in songs]),
        auc([-s["ratio"] for s in songs], lasted)))

    print("\nWeek-8 retention ratio by fifth (1 = holding peak, 5 = collapsed)")
    groups = fifths(songs)
    for i, g in enumerate(groups, 1):
        print("  %d  n=%d  ratio %.2f-%.2f  median run %g wks  26+ weeks %.0f%%" % (
            i, len(g), g[0]["ratio"], g[-1]["ratio"],
            statistics.median(s["weeks"] for s in g), long_share(g)))
    print("  top fifth / bottom fifth = %.1fx" % (long_share(groups[0]) / long_share(groups[4])))

    # Resample whole artists, so one act with many hits cannot drive the result.
    by_artist = defaultdict(list)
    for s in songs:
        by_artist[s["artist"]].append(s)
    names, rng, lifts = sorted(by_artist), random.Random(2026), []
    for _ in range(RESAMPLES):
        sample = [s for a in rng.choices(names, k=len(names)) for s in by_artist[a]]
        g = fifths(sample)
        if long_share(g[4]):
            lifts.append(long_share(g[0]) / long_share(g[4]))
    lifts.sort()
    print("  95%% range: %.1fx to %.1fx" % (
        lifts[int(0.025 * len(lifts))], lifts[int(0.975 * len(lifts))]))

    print("\nHits whose run ends at exactly 20 weeks")
    for a, b in ((1991, 2000), (2001, 2010), (2011, 2017), (2018, 2024)):
        runs = [int(s["total_weeks_on_chart"]) for s in hits if a <= int(s["debut_year"]) <= b]
        print("  %d-%d  %.1f%%  (n = %s)" % (a, b, 100 * runs.count(20) / len(runs), f"{len(runs):,}"))


if __name__ == "__main__":
    main()
