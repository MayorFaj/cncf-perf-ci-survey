# Protocol amendment 1: journal extension

Status: **registered before any new data collection**. Committed on 17 December 2026. Before this commit, the only new step taken was to list the branch names of twelve public repositories (`git ls-remote --heads`) to confirm that the histories named in Section 6 exist. No history file was downloaded or read.

Author: Mayowa Fajobi (ORCID 0009-0009-5848-5825)

This amendment extends the study registered in `PROTOCOL.md` (22 October 2026). Everything in `PROTOCOL.md`, including its eight recorded deviations, stays in force unless a section below changes it. Further changes after this commit will be logged in Section 11.

## 1. Why the study is being extended

The first report of this study was desk-rejected by the ICPE 2027 research track on 8 December 2026 as not sufficiently developed for that track. The extension addresses the gaps a journal reviewer is likely to raise: reliability checked on only 20% of projects and only at project level; reasons (RQ4) drawn only from files; a single 90-day window; descriptive counts only; and no evidence on whether keeping and comparing results catches more regressions.

New target: **Empirical Software Engineering** (Springer), regular research article. The data, scripts and this amendment will be archived on Zenodo with a DOI.

## 2. What does not change

- Population: the 77 graduated and incubating CNCF projects of 20 October 2026 (`data/cncf_projects_2026-10-20.csv`).
- Repository set, keyword scan, coding scheme and six-level outcome scale, as defined in `PROTOCOL.md` and `CODEBOOK.md`.
- RQ1 to RQ3 as worded in `PROTOCOL.md`.
- All existing data files. New data are added in new files with dates in their names; existing files are not overwritten.

## 3. Full double coding (replaces the 20% reliability check as the main reliability evidence)

- A second coder, an experienced platform engineer who did not take part in the first coding, codes **all 67 coded workflows and jobs** on every field (`test_kind`, `trigger`, `infrastructure`, `decision`, `persistence`) and assigns every project its outcome level, blind to the first coding, using `CODEBOOK.md` without its table of decided ambiguous cases.
- Agreement is reported per field and for the project outcome: percentage agreement and Cohen's kappa (weighted kappa for the ordinal outcome scale), each with a 95% bootstrap confidence interval (2,000 resamples, seed 20261217).
- Disagreements are resolved by discussion; each resolution is recorded with its reason in `data/reconciliation_2027.csv`.
- The earlier result (14 of 16 projects, kappa 0.79, before corrections) remains reported as a first check.
- The note that an AI coding agent produced identical labels is **no longer used as reliability evidence**. Any use of AI tools is disclosed in the article's methods section.

## 4. Recall check for "none" projects

- From the 30 projects coded **none**, a random sample of 15 (seed 20261217) is re-examined by hand: repository trees, documentation, organisation repositories and recent issues mentioning performance, benchmark, load, scale or latency.
- The survey (Section 5) also asks maintainers whether they run performance tests the study missed.
- We report how many of the 15 change level, and an estimated recall with its interval.

## 5. Triangulating RQ4 with maintainers

RQ4 is extended from documents to people:

- **Survey.** An online questionnaire to maintainers of all 77 projects, prioritising maintainers of the 21 projects with automated performance tests. Topics: whether the study's coding of their project is accurate; why results are or are not kept; why comparison is absent, switched off or loose; what hardware is available; what would make comparison worthwhile. Three-week window, two reminders.
- **Interviews.** Six to ten semi-structured interviews of about 30 minutes, chosen to cover each outcome level.
- **Analysis.** Open questions and interviews are coded thematically by two coders, starting from the three RQ4 themes already found in documents, with new themes allowed.
- **Ethics.** The study is run by an independent researcher with no institutional ethics board. It is a low-risk study of professional practice, and the following safeguards apply: an information sheet and informed consent before any question; participation is voluntary and can be withdrawn until analysis starts; no sensitive or personal questions; answers are anonymised and reported only in aggregate or as unattributed quotes; raw responses and recordings are stored privately and deleted after publication; no personal data are published. The article will state these safeguards and that no formal ethics review was available.
- The survey and interview guide are committed to `instruments/` before the first invitation is sent.

## 6. New RQ5: what would comparison have caught?

**RQ5. On the performance histories that projects already keep, how well do common decision rules detect regressions, and at what false-alarm cost?**

**Histories.** Machine-readable result histories kept in public repository branches, for the workflows coded as keeping results:

| Project | Repository | Branch |
|---|---|---|
| Buildpacks | buildpacks/pack | gh-pages |
| Open Policy Agent | open-policy-agent/opa | benchmarks |
| OpenTelemetry | open-telemetry/opentelemetry-python | gh-pages |
| OpenTelemetry | open-telemetry/opentelemetry-rust | gh-pages |
| OpenTelemetry | open-telemetry/opentelemetry-cpp | gh-pages |
| OpenTelemetry | open-telemetry/opentelemetry-java | benchmarks |
| OpenTelemetry | open-telemetry/opentelemetry-js | gh-pages |
| OpenTelemetry | open-telemetry/opentelemetry-collector | benchmarks |
| OpenTelemetry | open-telemetry/opentelemetry-collector-contrib | benchmarks |
| OpenTelemetry | open-telemetry/otel-arrow | benchmarks |
| OpenTelemetry | open-telemetry/opentelemetry-java-instrumentation | gh-pages |
| Keycloak | keycloak/keycloak-benchmark | result-data |

Each branch is cloned at a recorded commit. A **series** is one metric of one benchmark over time. A series is included if it has at least 30 data points; series with fewer are reported but not analysed. Histories kept in cloud buckets, private storage or dashboards without an export are out of scope for RQ5 and listed as such.

**Injected regressions.** For each included series, synthetic persistent step regressions are injected at a random point (avoiding the first 10 and last 10 points), at four sizes: **5%, 10%, 25% and 50%** worse. For each series and size, 100 injections are drawn (seed 20261217). Noise is not added; the series' own noise is used.

**Decision rules compared.**

1. Ratio to the previous result at **200%** (the github-action-benchmark default seen in the study).
2. Ratio to the previous result at **110%**.
3. A **fixed threshold** set at 1.5 times the median of the first 10 points, as a stand-in for a hand-set limit.
4. A **windowed statistical test**: one-sided Mann-Whitney U test of the latest 5 points against the previous 20, at alpha 0.01.
5. **Change point detection** with E-divisive means, using the open-source Hunter or Apache Otava implementation with default settings, run as new points arrive.
6. **Binary segmentation (BinSeg)**, the best and most robust method in the 2026 comparison of 12 change point methods by Costa et al. (arXiv:2610.09023), using the `ruptures` library with its default cost and a penalty fixed before the replay.
7. **The Mozilla Perfherder rule**: alert when a Student's t statistic between the windows before and after a point exceeds 7 and the change exceeds 2% (Besbes et al., arXiv:2606.18377).

Tool versions (github-action-benchmark, Apache Otava, ruptures) are pinned and recorded before the replay runs. Rule 1 is included as the common default, although it can only fire when a result is at least twice the previous one, so it cannot detect any of the injected sizes by construction. This is reported as an analytical result, with the replay as a check.

**Measures.**

- Detection rate: share of injections flagged within 10 points after the injection.
- Detection delay: points between injection and first flag.
- False alarms: flags per 100 points on the **original, uninjected** series.
- F1 with a matching margin of 1 and of 5 points, following Costa et al. (2026) and Besbes et al. (2026).

**Primary outcome**, declared in advance: detection rate at the **10% and 25%** sizes for rules 5 and 6, compared with rule 2. All other comparisons are secondary.

**Moderators.** Results are reported by series length and by coefficient of variation, because both studies above found that series length strongly affects change point accuracy.

**Real changes (exploratory).** Flags raised on original series by any rule are checked against commits and issues near that point; confirmed changes are reported as examples, not used to tune any rule.

**Limits stated in advance.** Injected steps are simpler than real regressions; histories come from a few projects, mostly OpenTelemetry; results show what these rules would do on these data, not how they generalise.

## 7. Second run-history snapshot

Run history is collected again between 20 and 25 January 2027 with the same workflow (`scripts/run_history.py`), giving about 180 days. We report whether any project's activity-adjusted outcome changes between the two snapshots. The first snapshot (`data/run_history_2026-10-23.csv`) is kept unchanged.

## 8. Statistics

- 95% Wilson confidence intervals on all proportions in RQ1 to RQ3.
- Exploratory comparisons, labelled as exploratory and limited to these three: automated testing by maturity (graduated vs incubating); keeping results by test kind; run success by infrastructure type. Fisher's exact test, with no correction claimed as confirmatory.
- No other inferential claims about the population, which is fully enumerated.

## 9. Related-work search

A documented search before writing: Google Scholar, ACM Digital Library, IEEE Xplore and arXiv for 2015 to 2026, using combinations of "performance testing", "benchmark", "performance regression", "continuous integration", "GitHub Actions", "change point", "cloud", "open source"; plus one round of backward and forward snowballing from Leitner and Bezemer (ICPE 2017) and dos Santos et al. (IST 2025). The search log is archived with the data.

## 10. Motivating example and overlap

The kgateway example is the author's own data and is also the subject of a companion industry paper accepted at ICSE 2027 (Software Engineering in Practice track). In the article it is cited as that paper, shortened, and presented as an illustration only. It is not part of the population and not used as evidence for any research question. The overlap is declared to the journal.

## 11. Timeline

- By 4 January 2027: second coder confirmed; survey, consent form and interview guide drafted.
- January 2027: full double coding and reconciliation; recall check; second run-history snapshot; related-work search.
- February 2027: survey and interviews; RQ5 replay.
- March 2027: analysis and writing.
- April 2027: review by one or two external readers; replication package archived; submission to Empirical Software Engineering, with an arXiv preprint.

## 12. Changes to this amendment

- 17 December 2026, before any RQ5 data were collected: rules 6 and 7, the F1 measures and the moderators were added after a documented literature search found two 2026 comparisons of change point methods. The primary outcome was moved from rule 1 to rules 5 and 6, because rule 1 cannot detect the injected sizes by construction.
- 22 December 2026, full double coding (Section 3), completed earlier than planned:
  - The second coder coded all 67 workflows and all 77 projects from a pack with blank sheets, the pinned commits and the codebook. The table of decided cases was removed, but some rules in that codebook copy still named projects as examples, so the coder was not fully blind to those cases. Agreement is also reported without the projects named there.
  - The second coder is a DevOps engineer. He is not the senior platform engineer who re-coded the 16-project sample in October 2026, so two different people have now checked the first coding.
  - The second coder reports about five evenings of work, no access to the study repository, the archive or the first coding, and that he made every coding decision himself. He used AI only to write Bash and Python scripts for retrieving, searching and checking files.
  - AI assistance was also used on the first coder's side to compute agreement, check disputed items against the pinned sources and suggest resolutions. The final values were decided by the two coders in writing.
  - Rules added at reconciliation are listed in `CODEBOOK.md`. They were agreed after both codings, so agreement is computed from the sheets as first returned.
  - Two projects, CoreDNS and Harbor, became automated without a row among the 67 workflows. Rows W68 and W69 were added and are not double coded.
  - Five test kinds and decisions on which both coders had agreed were changed so that the new rules apply everywhere (W08, W24, W26, W39, W59).
  - The second coder also collected run history from the public GitHub Actions API as a separate check. It covers 25 July to 23 October 2026, 21:40 UTC; the first collection ran to 23:21 UTC on 23 October. The activity-adjusted outcome uses the first collection, plus the second coder's finding of no runs for Harbor.
  - Seven of the 30 projects first coded none had been questioned by the second coder; six changed. The planned recall check (Section 4) is still to be done on projects that remain none.
