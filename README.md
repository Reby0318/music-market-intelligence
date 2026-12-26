# Signal vs. Noise
### Quantifying the Discovery Bottleneck in the Streaming Era

A business-intelligence analysis of **68 years of Billboard Hot 100 data (355,087 song-weeks, 1958–2026)**, measuring how the music industry's demand signal broke — and proposing a better metric to replace it.

**[Read the full paper →](paper/Signal-vs-Noise-Paper.md)** · **[Live project site →](https://Reby0318.github.io/music-market-intelligence/)**

---

## The question

The recorded music business grew **6.4% to US$31.7 billion in 2025** — an eleventh straight year of growth (IFPI). Yet **106,000 new tracks now arrive on streaming services every day**, **more than half of everything uploaded to Deezer is AI-generated**, and **streaming fraud drains roughly US$2 billion a year** from royalties.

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

\* Billboard removes most songs that fall below No. 50 after 20 weeks. About 35% of 1991–2010 hits end at exactly 20 weeks, so the old figure of 20 partly reflects that rule. The fall to 7 does not: the rule cannot end a run before week 20.

**And the finding that matters commercially:** a strong debut does not predict a long run. Across all 1,652 Top 40 hits that debuted in 2018–2024, better debuts went with slightly *shorter* runs (r = +0.28). Among the 947 that lasted eight weeks, **week-8 rank picks out the songs that reach 26 weeks far better than debut rank does: AUC 0.70 against 0.47, where 0.50 is a coin flip.**

Songs still holding near their peak at week eight go on to a 26-week run **47%** of the time. Songs that have collapsed do so **17%** of the time — a **2.7× separation** (95% range 1.9× to 4.5×), available early enough to act on. Reproduce these figures with `python3 scripts/05_early_signals.py`.

> **Recommendation: move the A&R and playlist decision gate from release-week velocity to week-8 retention.**

### Does it hold on newer songs?

Yes. I froze the test and ran it on hits that debuted from January 2025 to April 2026.

| | 2018–2024 | Newer songs |
|---|---|---|
| Original test: AUC at debut | 0.46 | 0.43 |
| Original test: **AUC at week 8** | 0.70 (n = 948) | **0.70** (n = 159, range 0.61 to 0.78) |
| Clean test: AUC at week 8, including songs that left early | 0.86 | 0.86 (n = 255) |

The clean test counts calendar weeks, leaves out holiday songs and keeps songs that had already dropped off. The result also survived a target that Billboard's 20-week rule can't affect, and leaving out songs from big album releases.

**What waiting costs:** at week 8, a hit that lasts still has 78% of its first 39 weeks' chart points ahead. At week 4 it has 90%, but the signal is weaker (0.75).

Run `python3 scripts/06_newer_songs.py` after steps 1 and 2. The plan at the top was written before the results. The 2018–2024 count is 948, not 947, because the archive has grown since the paper.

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
2. **Billboard changed its methodology** during the study period (streaming added 2007, video 2013, album-track rules revised ~2019–2021, and the rules for removing older songs tightened in October 2025). The 2018 structural break coincides with the algorithmic era but is not cleanly separable from chart-policy change.
3. **Rank is relative, not absolute** — it cannot measure the long tail, which is exactly where the AI and fraud problems concentrate.
4. The original week-8 analysis **conditions on survival** (n = 947 songs that lasted 8+ weeks) and counts weeks on the chart, not calendar weeks. `06_newer_songs.py` removes both limits.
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
