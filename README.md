# Signal vs. Noise
### Quantifying the Discovery Bottleneck in the Streaming Era

A business-intelligence analysis of **68 years of Billboard Hot 100 data (355,087 song-weeks, 1958–2026)**, measuring how hits have changed, and which early chart week best shows which songs will last.

**[Read the full paper →](paper/Signal-vs-Noise-Paper.md)** · **[Live project site →](https://Reby0318.github.io/music-market-intelligence/)**

---

## The question

The recorded music business grew **6.4% to US$31.7 billion in 2025** — an eleventh straight year of growth (IFPI). Yet **106,000 new tracks now arrive on streaming services every day**, **by mid-2026 more than half of new daily uploads to Deezer were fully AI-generated**, though they drew only 1–3% of streams. Fraud-detection firm Beatdapp estimates that **streaming fraud takes about US$2 billion a year** from royalties.

The industry's binding constraint has flipped from supply to verification. Music is infinite; **trustworthy evidence of durable human demand is scarce**. Signing, playlisting, marketing, royalty payment and AI catalog licensing all depend on a signal that has become noisy, gameable, and increasingly synthetic.

**So: has the relationship between early commercial performance and durable demand actually changed — and what should companies measure instead?**

---

## What the data shows

| Finding | Then | Now |
|---|---|---|
| Top 40 hits peaking in **week one** | 5.1% (1995), 0.6% (2000) | **72.7% (2024)** |
| Median **chart life** of a hit | 20–22 weeks (every year 1995–2017)* | **7 weeks (2024)** |
| **"Slow Burn"** hits (built over time) | 72% of the market (CD era) | **26% (2018–present)** |
| Chart held by music **over a year old** | under 2% for four decades | **7.9% (2025)** |
| Artists reaching the **Top 10 for the first time** | ~50/year (1960s) | **14 (2025)** |

\* Billboard removes falling songs at set weeks and ranks. Before 25 October 2025 the tiers were 20 weeks below No. 50 and 52 weeks below No. 25; since then they are 20 weeks/No. 50, 26/No. 25, 52/No. 10 and 78/No. 5. No tier ends a run before week 20. About 35% of 1991–2010 hits end at exactly 20 weeks, so the old figure of 20 partly reflects that rule. The fall to 7 does not: the rule cannot end a run before week 20.

**And the finding that matters commercially:** a high debut helps, but week eight tells you far more. Among songs that debuted in the Top 40, chart rank picks the lasting song from a pair **72 times in 100 at debut and 95 times in 100 at week eight**. A coin flip gets 50. The result is the same on newer songs the test had never used.

| Rank used | 2018–2024 (n = 1,184) | January 2025 to April 2026 (n = 182) |
|---|---|---|
| **Debut** | **0.72** (0.66 to 0.77) | **0.72** (0.59 to 0.81) |
| Week 2 | 0.86 | 0.83 |
| Week 4 | 0.92 | 0.89 |
| Week 6 | 0.93 | 0.94 |
| **Week 8** | **0.95** (0.93 to 0.96) | **0.95** (0.91 to 0.98) |

Numbers are AUC: the chance that a lasting song ranks above one that didn't last. A song lasts if it spends 26 or more of its first 39 weeks on the chart. Ranges come from resampling artists.

| Debut position | 2018–2024 | January 2025 to April 2026 |
|---|---|---|
| No. 1–10 | 78 of 310 lasted (25%) | 15 of 36 (42%) |
| No. 11–20 | 23 of 287 (8%) | 7 of 33 (21%) |
| No. 21–40 | 33 of 587 (6%) | 10 of 113 (9%) |

> **Recommendation: use the debut as a hint, check again at week four, and make the biggest spending decision at week eight.** At week eight, a newer song that lasts still has 72% of its first 39 weeks' chart points ahead.

Reproduce with `python3 scripts/07_fair_debut_test.py` after steps 1 and 2.

### Correction, December 26, 2026

Earlier versions said the debut was no better than a coin flip (AUC 0.47). **That was wrong.** The test included only songs that reached the Top 40 at some point. A song that debuted at No. 100 was counted if it later climbed, but not if it vanished, which made low debuts look better than they are. The corrected test chooses songs by what is known on day one.

The same check removed a second claim, that early chart positions have lost value over time. The debut scored about the same in every period since 1991:

| Every Hot 100 debut | Debut rank | Week 8 rank |
|---|---|---|
| 1991–2004 | 0.60 | 0.83 |
| 2005–2013 | 0.57 | 0.83 |
| 2014–2017 | 0.57 | 0.88 |
| 2018–2024 | 0.60 | 0.93 |

The earlier tests are kept in `05_early_signals.py` and `06_newer_songs.py`, with a warning at the top of each.

### Earlier research

Lech, Lehmann and Juul (2025) studied 65 years of the same chart. They had already shown that most songs now spend less time on it, that top songs last longer, that fewer new artists get in, and that songs follow a few typical paths. My results on shorter chart runs, types of hits and new artists overlap with theirs. This paper adds a focus on Top 40 songs, a simple four-type model based on speed and length of run, and a test of which early week best picks out lasting songs.

Lech, M. E., Lehmann, S., & Juul, J. L. (2025). Is it getting harder to make a hit? Evidence from 65 years of US music chart history. EPJ Data Science. https://doi.org/10.1140/epjds/s13688-025-00571-9

---

## Repository contents

```
music-market-intelligence/
├── paper/          Full research paper (Markdown, Word, HTML)
├── scripts/        Python pipeline and tests (standard library only)
├── data/           Data dictionary + cleaned, analysis-ready CSVs
├── analysis/       Findings summary and full results tables
└── docs/           Project website (GitHub Pages)
```

---

## Reproduce it in three commands

No libraries to install. No API keys. No paid accounts. Python 3 only.

```bash
python3 scripts/01_download_data.py    # fetch the public Billboard archive
python3 scripts/02_clean_data.py       # clean + validate  -> 355,087 rows
python3 scripts/03_build_kpis.py       # build the analysis tables
```

**Outputs (in `data/processed/`):**

| File | Rows | Contents |
|---|---|---|
| `yearly_kpis.csv` | 69 | The five KPIs, one row per chart year |
| `song_summary.csv` | 32,688 | Lifecycle metrics + segment, one row per song |
| `artist_summary.csv` | 8,837 | Career metrics, one row per artist |
| `chart_weeks_tableau.csv` | 191,187 | 1990-present weekly extract for Tableau |
| `fair_debut_test.csv` | 114 | Results of the corrected debut test |
| `newer_songs.csv` | 86 | Results of the test on 2025–2026 songs |
| `cleaning_log.txt` | — | Audit trail of every cleaning decision |

Connect Tableau or Excel directly to these files. Full field definitions: **[data/DATA_DICTIONARY.md](data/DATA_DICTIONARY.md)**.

---

## Method

**Source.** Billboard Hot 100 complete weekly archive — free, public, no login, refreshed weekly: [github.com/utdata/rwd-billboard-data](https://github.com/utdata/rwd-billboard-data)

**Why chart rank.** Stream counts are not comparable across decades because the units changed — singles sold, downloads, streams. **Chart rank is a relative measure of demand within a market at a point in time**, so 1975 and 2025 stay comparable. It is also the only complete, free, login-free demand record spanning both the physical and streaming eras, which makes this analysis fully reproducible by anyone.

**The five KPIs.**

| KPI | Definition |
|---|---|
| **Debut-Peak Rate** | % of a year's Top 40 debut cohort peaking in week 1 |
| **Chart Half-Life** | Median total chart weeks for that cohort |
| **Durability Rate** | % of that cohort lasting 26+ weeks |
| **Catalog Crowding** | % of chart slots held by songs first charted 12+ months earlier |
| **Breakthrough Rate** | Artists reaching the Top 10 for the first time ever |

**The segmentation model.** Every Top 40 song is placed on speed-to-peak × longevity:

|  | Short life | Long life |
|---|---|---|
| **Fast peak** | **Spike** — attention that never converted | **Instant Standard** — launched big and held |
| **Slow peak** | **Grinder** — climbed slowly, never caught | **Slow Burn** — the classic developing hit |

**Two analytical guards, applied throughout:**
- **Right-censoring.** Songs from the two most recent years have not finished charting, so their cohorts are flagged `cohort_censored = 1` and **all trend claims stop at 2024**.
- **Artist-name parsing.** Billboard packs all credits into one text field. Splitting on `&` destroys real act names (Kool & The Gang → "Kool"; Earth, Wind & Fire → "Earth"). The pipeline splits only on explicit guest joiners — a bug found, fixed, and documented rather than hidden.

---

## Tools

| Tool | Role |
|---|---|
| **Python 3** (standard library only) | Download, clean, validate, aggregate |
| **Tableau** | Data extracts prepared for dashboards; none published yet |
| **Microsoft Excel** | Independent reproduction of every finding |
| **GitHub Pages** (free) | Project website |

Deliberately no paid tools, no cloud warehouse, and no third-party Python packages, so anyone can clone this repository and reproduce every number in it in under five minutes.

---

## Limitations

Stated up front, because they bound what the findings support:

1. The Hot 100 is a **US chart** — it says nothing about Latin America, MENA or Africa, the fastest-growing markets of 2025.
2. **Billboard changed its methodology** during the study period (streaming added 2007, video 2013, paid streams counted above free ones from 2018, album-track rules revised ~2019–2021, removal rules tightened in October 2025, new stream weights from the chart dated 17 January 2026, and no YouTube data from the chart dated 31 January 2026). The data runs to 22 August 2026, so its last seven months have no YouTube data. The 2018 structural break coincides with the algorithmic era but is not cleanly separable from chart-policy change.
3. **Rank is relative, not absolute** — it cannot measure the long tail, which is exactly where the AI and fraud problems concentrate.
4. **Later weeks always know more**, partly because songs that have left the chart by week 8 rarely return. The choice is how long a team can afford to wait. The newer group is small: 182 songs, of which 32 lasted. It also spans three Billboard changes: the October 2025 removal tiers, the January 2026 stream weights and YouTube's exit.
5. **The 20-week removal rule shapes chart life.** Runs that end at week 20 may reflect the rule rather than listeners.
6. The 2025 partial reversion is **unexplained** and should not be read either way until 2027 data closes it.

Full discussion in **[§7 of the paper](paper/Signal-vs-Noise-Paper.md#7-limitations)**.

---

## Sources

Industry context is drawn from IFPI's *Global Music Report 2026*, Luminate's *2025 Year-End Music Report*, Deezer's AI-upload disclosures, and reporting from Music Business Worldwide, TechCrunch, WIPO and Forbes. All 15 sources are linked in **[§10 of the paper](paper/Signal-vs-Noise-Paper.md#10-sources)**.

---

## Author

**Rebecca Wu** — classically trained musician, Master of Music, MBA candidate. Working at the intersection of **music, business and data**.

*Portfolio: [reby0318.github.io](https://reby0318.github.io)* · *LinkedIn: [tingyun-wu](https://www.linkedin.com/in/tingyun-wu/)*

---

## License

Code and analysis: MIT (see [LICENSE](LICENSE)). Billboard chart data remains subject to the terms of its source archive and is used here for non-commercial research. Billboard is a trademark of Billboard Media, LLC, which is not affiliated with this project.
