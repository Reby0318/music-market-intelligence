"""
07_fair_debut_test.py
---------------------
Corrects the debut result. Written December 26, 2026, after a problem was found in 05 and 06.

THE PROBLEM
  05 and 06 test songs that reached the Top 40 at some point. A song that debuted at No. 100 is in that
  group only if it later climbed; one that debuted at No. 100 and vanished is left out. Low debuts
  therefore look better than they are, and the debut looked like a coin flip. It isn't.

THE FIX
  Choose songs using only what is known on day one:
    main group   songs that DEBUTED in the Top 40
    wide group   every song that debuted anywhere on the Hot 100
  Everything else matches the clean test in 06: calendar weeks, no holiday songs, songs that have left
  the chart stay in at rank 101, and a song lasts if it spends 26 of its first 39 weeks on the chart.
  Ranges come from resampling whole artists.

  It also checks whether the debut has lost value over time, using every Hot 100 debut since 1991.

Run:  python3 scripts/07_fair_debut_test.py       (after 01 and 02; under a minute)
No third-party libraries required.
"""

import csv
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("newer_songs", os.path.join(HERE, "06_newer_songs.py"))
t = importlib.util.module_from_spec(spec)
spec.loader.exec_module(t)


def main():
    history, last = t.load_songs(everyone=True, since=1991)
    history = [s for s in history if not s["holiday"]]
    songs = [s for s in history if s["first"].year >= 2018]
    eras = {"2018-2024": [s for s in songs if s["first"].year <= 2024],
            "new songs": [s for s in songs if s["first"].year >= 2025 and s["age"] >= t.WINDOW]}
    groups = {"debuted in the Top 40": lambda s: t.at(s, 1) <= 40, "every Hot 100 debut": lambda s: True}
    rows = []
    print(f"Charts run to {last}")
    for group, keep in groups.items():
        for era, everyone in eras.items():
            chosen = [s for s in everyone if keep(s)]
            n, k = len(chosen), sum(s["lasted"] for s in chosen)
            print(f"\n{group}, {era}: n = {n:,}, lasted {k} ({100 * k / n:.0f}%)")
            for week in t.WEEKS:
                v = t.show(f"rank at week {week}", chosen, t.rank_auc(week))
                rows.append(["AUC", group, era, n, k, week, *(f"{x:.3f}" for x in v)])
            v = t.show("GAP, week 8 minus debut", chosen, t.gap(8))
            rows.append(["gap", group, era, n, k, 8, *(f"{x:.3f}" for x in v)])
            for a, b in ((1, 10), (11, 20), (21, 40), (41, 100)):
                part = [s for s in chosen if a <= t.at(s, 1) <= b]
                if part:
                    lasted = sum(s["lasted"] for s in part)
                    print(f"  debuted No. {a}-{b}: {lasted} of {len(part)} lasted ({t.share(part):.0f}%)")
                    rows.append([f"% lasted, debut No. {a}-{b}", group, era, len(part), lasted, 1, f"{t.share(part):.1f}", "", ""])
            winners = [s for s in chosen if s["lasted"]]
            for week in t.WEEKS:
                rows.append(["% of chart points left, songs that last", group, era, k, k, week, f"{t.points_left(winners, week):.1f}", "", ""])
            print("  chart points left for songs that last: " + ", ".join(f"wk {w} {t.points_left(winners, w):.0f}%" for w in t.WEEKS))
    print("\nHAS THE DEBUT LOST VALUE? every Hot 100 debut, by period")
    for a, b in ((1991, 2004), (2005, 2013), (2014, 2017), (2018, 2024)):
        chosen = [s for s in history if a <= s["first"].year <= b]
        for week in (1, 8):
            v = t.show(f"{a}-{b}, rank at week {week}", chosen, t.rank_auc(week))
            rows.append(["AUC by period", "every Hot 100 debut", f"{a}-{b}", len(chosen), sum(s["lasted"] for s in chosen), week, *(f"{x:.3f}" for x in v)])
    with open(os.path.join(t.PROC, "fair_debut_test.csv"), "w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerows([["measure", "group", "songs", "n", "lasted", "week", "value", "low", "high"], *rows])


if __name__ == "__main__":
    main()
