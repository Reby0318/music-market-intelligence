"""
06_newer_songs.py
-----------------
Does the week-8 advice hold on songs it has never seen, and what does waiting cost?

PLAN, written December 25, 2026, before any result for newer songs was computed

  Old songs   Top 40 hits that debuted 2018-2024 (used to set every rule)
  New songs   Top 40 hits that debuted from January 2025 and have had 39 weeks to play out
  Same test   The original definition from 05_early_signals.py, unchanged
  Clean test  Fixes three weaknesses of the original:
                1. Week 8 means eight calendar weeks after the debut, not the 8th week on the chart
                   (a Christmas song's 8th chart week can come years later)
                2. Holiday songs are left out
                3. Songs that already left the chart stay in, ranked 101, so nothing is chosen by survival
              A song "lasts" if it spends 26 or more of its first 39 weeks on the chart.
  It holds if week 8 beats the debut on new songs, and the 95% range of that gap stays above zero.
              Ranges come from resampling whole artists.
  Try to break it
                a. Billboard's removal rule (20 weeks below No. 50 at its loosest tier) could create the result.
                   Use a target that rule can't touch: 8 or more Top 40 weeks after week 8, within week 20.
                b. Album releases put many songs on the chart at once. Leave out songs that debuted with
                   four or more others by the same artist.
                c. Is waiting needed at all? Test "how many songs did this artist debut that week",
                   which is known on day one.
  Price the wait
                Share of a song's chart points (101 minus rank) still to come after each week.
  The rule    The rank cutoff that best splits old songs at week 8 (highest true minus false rate), then frozen.

CORRECTION, December 26, 2026
  Every group above holds only songs that reached the Top 40 at some point. A song that debuted at No. 100
  got in only if it later climbed, so the debut looks worse here than it is. Do not use the debut numbers
  from this script. 07_fair_debut_test.py chooses songs by what is known on day one.

Run:  python3 scripts/06_newer_songs.py       (after 01 and 02; under a minute)
No third-party libraries required.
"""

import csv
import os
import random
from collections import Counter, defaultdict
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
PROC = os.path.join(HERE, "..", "data", "processed")
WINDOW, LONG_RUN, GONE, RESAMPLES = 39, 26, 101, 1000
WEEKS = (1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 16)


def load_songs(everyone=False, since=2018):
    """One record per Top 40 hit (or per charted song) since a given year: rank in each calendar week after the debut."""
    runs, info = defaultdict(list), {}
    with open(os.path.join(PROC, "chart_weeks_clean.csv"), encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            runs[r["song_key"]].append((date.fromisoformat(r["chart_week"]), int(r["rank"])))
            info[r["song_key"]] = (r["title"], r["primary_artist"], r["is_holiday_song"] == "1")
    last = max(run[-1][0] for run in runs.values())
    songs = []
    for key, run in runs.items():
        run.sort()
        first = run[0][0]
        if first.year < since:
            continue
        by_week = {(d - first).days // 7 + 1: rank for d, rank in run}
        songs.append({"title": info[key][0], "artist": info[key][1], "holiday": info[key][2], "first": first,
                      "ranks": [rank for _, rank in run], "week": by_week, "hit": min(by_week.values()) <= 40,
                      "age": (last - first).days // 7 + 1})
    together = Counter((s["artist"], s["first"]) for s in songs)
    for s in songs:
        s["together"] = together[s["artist"], s["first"]]
        s["lasted"] = sum(w <= WINDOW for w in s["week"]) >= LONG_RUN
        s["stayed_top40"] = sum(s["week"].get(w, GONE) <= 40 for w in range(9, 21)) >= 8
    return [s for s in songs if everyone or s["hit"]], last


def at(song, week):
    return song["week"].get(week, GONE)


def auc(scores, lasted):
    """Chance that a lasting song scores higher than a short-lived one. Counts by value, so it is fast."""
    yes, no = Counter(s for s, l in zip(scores, lasted) if l), Counter(s for s, l in zip(scores, lasted) if not l)
    n_yes, n_no = sum(yes.values()), sum(no.values())
    if not n_yes or not n_no:
        return float("nan")
    below, total = 0, 0.0
    for value in sorted(set(yes) | set(no)):
        total += yes[value] * (below + 0.5 * no[value])
        below += no[value]
    return total / (n_yes * n_no)


def resample(songs, measure, seed=2026):
    by_artist = defaultdict(list)
    for s in songs:
        by_artist[s["artist"]].append(s)
    names, rng, out = sorted(by_artist), random.Random(seed), []
    for _ in range(RESAMPLES):
        value = measure([s for a in rng.choices(names, k=len(names)) for s in by_artist[a]])
        if value == value:
            out.append(value)
    out.sort()
    return out[int(0.025 * len(out))], out[int(0.975 * len(out)) - 1]


def rank_auc(week, target="lasted"):
    return lambda songs: auc([-at(s, week) for s in songs], [s[target] for s in songs])


def gap(week, target="lasted"):
    return lambda songs: rank_auc(week, target)(songs) - rank_auc(1, target)(songs)


def show(name, songs, measure):
    low, high = resample(songs, measure)
    value = measure(songs)
    print(f"  {name:<46}{value:.2f}   ({low:.2f} to {high:.2f})")
    return value, low, high


def cutoff(songs):
    def split(c):
        yes, no = [s for s in songs if s["lasted"]], [s for s in songs if not s["lasted"]]
        return sum(at(s, 8) <= c for s in yes) / len(yes) - sum(at(s, 8) <= c for s in no) / len(no)
    return max(range(1, 101), key=split)


def share(songs):
    return 100 * sum(s["lasted"] for s in songs) / len(songs) if songs else float("nan")


def points_left(songs, week):
    """Share of all chart points in the first 39 weeks that come after this week."""
    total = sum(GONE - r for s in songs for w, r in s["week"].items() if w <= WINDOW)
    return 100 * sum(GONE - r for s in songs for w, r in s["week"].items() if week < w <= WINDOW) / total


def main():
    songs, last = load_songs()
    old = [s for s in songs if s["first"].year <= 2024]
    new = [s for s in songs if s["first"].year >= 2025 and s["age"] >= WINDOW]
    print(f"Charts run to {last}. Newest song tested debuted {max(s['first'] for s in new)}.")
    rows = []

    print("\nSAME TEST as the original (8th week on the chart, survivors only)")
    for name, group in (("2018-2024", old), ("new songs", new)):
        kept = [s for s in group if len(s["ranks"]) >= 8]
        lasted = [len(s["ranks"]) >= LONG_RUN for s in kept]
        first, eighth = (auc([-s["ranks"][i] for s in kept], lasted) for i in (0, 7))
        print(f"  {name}: n = {len(kept)}, lasted {sum(lasted)}. Debut {first:.2f}, week 8 {eighth:.2f}")
        rows.append(["same test", name, len(kept), sum(lasted), 1, f"{first:.3f}", "", ""])
        rows.append(["same test", name, len(kept), sum(lasted), 8, f"{eighth:.3f}", "", ""])

    old, new = ([s for s in g if not s["holiday"]] for g in (old, new))
    print("\nCLEAN TEST (calendar weeks, no holiday songs, everyone included)")
    for name, group in (("2018-2024", old), ("new songs", new)):
        n, k = len(group), sum(s["lasted"] for s in group)
        print(f" {name}: n = {n}, lasted {k} ({100 * k / n:.0f}%)")
        for week in WEEKS:
            v = show(f"rank at week {week}", group, rank_auc(week))
            rows.append(["clean test", name, n, k, week, *(f"{x:.3f}" for x in v)])
        v = show("GAP, week 8 minus debut", group, gap(8))
        rows.append(["gap", name, n, k, 8, *(f"{x:.3f}" for x in v)])

    print("\nTRY TO BREAK IT")
    for name, group in (("2018-2024", old), ("new songs", new)):
        print(f" {name}")
        for label, week in (("a. rule-proof target, debut", 1), ("a. rule-proof target, week 8", 8)):
            v = show(label, group, rank_auc(week, "stayed_top40"))
            rows.append(["rule-proof target", name, len(group), sum(s["stayed_top40"] for s in group), week, *(f"{x:.3f}" for x in v)])
        alone = [s for s in group if s["together"] < 5]
        for label, week in (("b. no album releases, debut", 1), ("b. no album releases, week 8", 8)):
            v = show(f"{label} (n = {len(alone)})", alone, rank_auc(week))
            rows.append(["no album releases", name, len(alone), sum(s["lasted"] for s in alone), week, *(f"{x:.3f}" for x in v)])
        v = show("c. day one: songs debuted together", group, lambda g: auc([-s["together"] for s in g], [s["lasted"] for s in g]))
        rows.append(["songs debuted together", name, len(group), sum(s["lasted"] for s in group), 1, *(f"{x:.3f}" for x in v)])

    c = cutoff(old)
    print(f"\nTHE RULE, set on old songs: No. {c} or better at week 8")
    for name, group in (("2018-2024", old), ("new songs", new)):
        yes, no = [s for s in group if at(s, 8) <= c], [s for s in group if at(s, 8) > c]
        print(f"  {name}: {len(yes)} pass and {share(yes):.0f}% last. {len(no)} fail and {share(no):.0f}% last")
        rows.append([f"rule: No. {c} or better", name, len(yes), sum(s["lasted"] for s in yes), 8, f"{share(yes):.1f}", "", ""])
        rows.append([f"rule: worse than No. {c}", name, len(no), sum(s["lasted"] for s in no), 8, f"{share(no):.1f}", "", ""])

    print("\nPRICE THE WAIT: share of chart points still to come")
    for name, group in (("2018-2024", old), ("new songs", new)):
        winners = [s for s in group if s["lasted"]]
        print(f" {name}  week: all hits / songs that last")
        for week in WEEKS:
            a, b = points_left(group, week), points_left(winners, week)
            print(f"  {week:>3}: {a:.0f}% / {b:.0f}%")
            rows.append(["points left, all hits", name, len(group), "", week, f"{a:.1f}", "", ""])
            rows.append(["points left, songs that last", name, len(winners), "", week, f"{b:.1f}", "", ""])

    with open(os.path.join(PROC, "newer_songs.csv"), "w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerows([["test", "songs", "n", "lasted", "week", "value", "low", "high"], *rows])


if __name__ == "__main__":
    main()
