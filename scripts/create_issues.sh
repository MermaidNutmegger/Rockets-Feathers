#!/usr/bin/env bash
# Creates the project's labels and issues on GitHub.
# Safe to re-run: an issue whose exact title already exists (open or closed) is skipped.
# Requires the GitHub CLI (https://cli.github.com), authenticated with `gh auth login`.
# Usage, from inside the repo:  bash scripts/create_issues.sh
set -euo pipefail

command -v gh >/dev/null 2>&1 || { echo "GitHub CLI (gh) not found." >&2; exit 1; }
gh auth status >/dev/null 2>&1 || { echo "Not logged in: run 'gh auth login' first." >&2; exit 1; }

existing="$(mktemp)"
trap 'rm -f "$existing"' EXIT
gh issue list --state all --limit 1000 --json number,title \
  --jq '.[] | "\(.number)\t\(.title)"' > "$existing"

label() { gh label create "$1" --color "$2" --description "$3" --force >/dev/null; }

# issue LABELS TITLE BODY
# Creates the issue unless one with the same title exists; sets N to its number either way.
issue() {
  local labels="$1" title="$2" body="$3" url
  N="$(awk -F '\t' -v t="$title" '$2 == t { print $1; exit }' "$existing")"
  if [ -n "$N" ]; then
    echo "  = #$N $title (already exists)"
    return 0
  fi
  url="$(gh issue create --title "$title" --label "$labels" --body "$body")"
  N="${url##*/}"
  printf '%s\t%s\n' "$N" "$title" >> "$existing"
  echo "  + #$N $title"
}

echo "Labels"
label "phase-0"  "cfd3d7" "Setup"
label "phase-1"  "0e8a16" "First result: national price vs cost"
label "phase-1b" "1d76db" "Station-level data collector"
label "phase-2"  "5319e7" "Econometric core"
label "phase-3"  "d93f0b" "Local competition and mechanisms"
label "phase-3b" "fbca04" "Who leads, who follows"
label "phase-4"  "b60205" "Write-up and polish"
label "optional" "ededed" "Stretch goal"
label "urgent"   "e11d21" "Delay loses data permanently"

echo "Phase 0: Setup"
issue phase-0 "Push the skeleton to GitHub" \
  "Create an empty repo (no README), then push the unzipped skeleton."
issue phase-0 "Install the environment from requirements.lock" \
  "Python 3.12+. Check: \`pip freeze --exclude-editable\` matches requirements.lock (ignoring its comment lines). The lock was generated on Linux; on Windows pip also installs colorama, which pytest needs there."
issue phase-0 "Add your name to LICENSE" \
  "Replace YOUR NAME on line 3."
issue phase-0 "Rewrite the docs/DECISIONS.md header in your own words" \
  "Public text should read as yours."
issue phase-0 "Install the pre-commit secret scan" \
  "Run \`pre-commit install\`. The gitleaks hook then checks every commit for credentials. The first run builds gitleaks, and pre-commit downloads Go if it isn't installed."
issue phase-0 "Confirm CI passes and add the status badge" \
  "After the first push, check the Actions tab is green, then add to README.md (replace OWNER):
\`![tests](https://github.com/OWNER/rockets-and-feathers/actions/workflows/tests.yml/badge.svg)\`"

echo "Phase 1b: Data collector (runs alongside Phase 1, starting first)"
issue "phase-1b,urgent" "Start daily snapshots of the public Fuel Finder CSV" \
  "Every uncollected day may be lost for good, so start before anything else. Save each download with a UTC timestamp in its filename and call \`rf.provenance.record_source()\`. Keep files in data/raw/ (git-ignored) until the storage decision is made. Done when snapshots accumulate daily."
issue phase-1b "Read the Fuel Finder terms of use" \
  "Record what they allow (storage, redistribution, publication) in docs/SOURCES.md."
issue phase-1b "Decide where raw snapshots are stored" \
  "Decide after reading the terms. Options: keep out of git (current default), GitHub release assets, or a separate data branch. A year of snapshots in main would bloat the history. Record the choice in docs/DECISIONS.md."
issue phase-1b "Find out what Fuel Finder history exists" \
  "API, CSV and any other sources. Decides how much the collector matters for the earliest months."
issue phase-1b "Script: download snapshot, timestamp it (UTC), append to database" \
  "Store timestamps in UTC; convert for display only."
issue phase-1b "Schedule the collector" \
  "Before relying on a hosted runner, test that the data source responds from it."
issue phase-1b "Monitoring: log station counts, fail loudly on sharp drops" \
  "A silent failure is the main way collectors die."
issue phase-1b "Keep scheduled workflows from being disabled" \
  "In a public repository, GitHub disables scheduled workflows after 60 days without repository activity (GitHub Docs: Disabling and enabling a workflow). Add a safeguard or a recurring check."

echo "Phase 1: First result"
issue phase-1 "Download DESNZ weekly road fuel prices" \
  "Two CSVs: 2003 to 2017, and 2018 onwards. Call \`record_source()\` for each file. Check every date is a Monday and look for missing weeks."
issue phase-1 "Download daily Brent crude prices" \
  "Choose and record the series: EIA Europe Brent Spot Price FOB (RBRTE, daily, US\$ per barrel) or ICE Brent futures. Record the choice in docs/DECISIONS.md."
issue phase-1 "Download daily GBP/USD from the Bank of England" \
  "Series XUDLUSS: spot exchange rate, US\$ into sterling, i.e. US\$ per £1. Note the Bank of England Database terms in docs/SOURCES.md."
issue phase-1 "Build dated fuel duty table from official records" \
  "Cover every change from 2003 onward, with a source for each row.
Current rates: HM Treasury, Budget 2026 (28 October 2026) and Budget 2026: Overview of Tax Legislation and Rates. The 2026 path was revised three times (Fuel duty rates 2026 to 2027, Feb 2026; Amended Fuel Duty rates 2026 to 2027, May 2026; Budget 2026), and none of the announced 2026 increases took effect.
The 5p cut took effect at 6pm on 23 March 2022, so treat that date explicitly.
Acceptance tests: duty('2026-12-07') == 52.95 and duty('2022-03-22') == 57.95."
issue phase-1 "Build dated VAT table" \
  "VAT was not 20% for the whole series. Standard rate: 17.5% until 30 Nov 2008; 15% from 1 Dec 2008; 17.5% from 1 Jan 2010; 20% from 4 Jan 2011 (HMRC manual VATTOS7410; GOV.UK VAT rates). Test each boundary date."
issue phase-1 "Write crude_cost_ppl() in src with a test" \
  "FX direction: £ = US\$ ÷ XUDLUSS. Test: \$100/barrel at 1.25 US\$/£ gives 50.32p per litre."
issue phase-1 "Write pretax_price() in src with a test" \
  "pre-tax = pump ÷ (1 + VAT) − duty, using the dated tables."
issue phase-1 "Choose how to align daily costs with weekly pump prices" \
  "DESNZ weekly prices are collected on Mondays and are prices for that day; when Monday is a bank holiday they are collected the next working day. Recheck the current methodology note. Options: reference-day value, or trailing 7-day mean. Both are defensible: record the choice as D1 in docs/DECISIONS.md and run the other as a robustness check. Unit tests: a bank-holiday week maps to the Tuesday; FX direction."
issue phase-1 "Chart: pre-tax price vs cost, plus the gap" \
  "The gap is the combined refining and retail margin."
issue phase-1 "Update README with the chart and three lines on what it shows" \
  "Keep it short; Phase 4 polishes it."

echo "Phase 2: Econometric core"
issue phase-2 "Unit root tests (ADF + KPSS) on prices and costs" \
  "ADF and KPSS have opposite null hypotheses; report both."
issue phase-2 "Engle-Granger cointegration test; save residuals" \
  "The residuals are the equilibrium-error series used in the ECM."
issue phase-2 "Fix and document the error-correction sign convention" \
  "Decide which residual sign means price above equilibrium before estimating. Goes in the pre-registration."
issue phase-2 "Write and tag the pre-registration" \
  "Fill in the Pre-registration section of docs/DECISIONS.md, including the Phase 3 rows (zonal pricing, standard errors, multiple testing, power). Commit, then tag prereg-v1. Done when the tag predates the first results commit."
PREREG="$N"
issue phase-2 "Estimate asymmetric ECM (lags by info criteria, Newey-West SEs)" \
  "Blocked by #$PREREG: do not estimate before the pre-registration is tagged."
issue phase-2 "Wald tests: rise vs fall coefficients" \
  "Run the pre-registered primary hypothesis (#$PREREG) first; report the others as secondary."
issue phase-2 "Cumulative response chart (10p rise vs 10p fall)" \
  "Pence passed through after 1, 2, 4 and 8 weeks."
issue phase-2 "Bootstrap confidence bands (block or sieve)" \
  "Respect autocorrelation; a naive resample understates uncertainty."
issue phase-2 "Robustness: petrol and diesel separately" \
  "Listed in the pre-registration."
issue phase-2 "Robustness: lag lengths, pre/post-2022 split, alternative alignment" \
  "Includes the alignment option not chosen in D1."
issue phase-2 "Refined-product cost specification" \
  "Treat as a core specification: crude mixes refining and retail behaviour."
issue phase-2 "Natural experiment: March 2022 duty cut pass-through" \
  "The cut took effect at 6pm on 23 March 2022."

echo "Phase 3: Local competition and mechanisms"
issue phase-3 "Geocode postcodes with postcodes.io" \
  "Gives coordinates and statistical area codes for the joins below."
issue phase-3 "Test for zonal or centralised pricing" \
  "Do this before building competition measures. Check whether same-brand stations far apart change prices in lockstep (same day, same size). If prices are set centrally, local competition cannot show up in those stations' prices. How the analysis adapts is pre-registered (#$PREREG)."
issue phase-3 "Competition measures: rivals within 1/3/5 miles" \
  "Primary radius is pre-registered (#$PREREG)."
issue phase-3 "Distance to nearest supermarket forecourt" \
  "Supermarkets are the usual aggressive price-cutters."
issue phase-3 "Flag rivals sharing a brand or operator" \
  "Rivals under one owner are not real competition."
issue phase-3 "Identify motorway service stations" \
  "A natural low-competition group."
issue phase-3 "Join ONS rural-urban classification" \
  "So rural is not mistaken for uncompetitive."
issue phase-3 "Join English Indices of Deprivation" \
  "England only to start; Scotland and Wales publish separate indices."
issue phase-3 "Write and document price cleaning rules" \
  "Prices are self-reported. Rules for implausible values and short-lived spikes, applied in code and pre-registered (#$PREREG)."
issue phase-3 "Describe price levels and dispersion vs competition" \
  "Descriptive only: no causal language."
issue phase-3 "Power: minimum detectable effect" \
  "Given the number of stations and of cost rises and falls in the collection window, what effect could be detected? Do before estimating; recorded in #$PREREG."
issue phase-3 "Estimate station-level pass-through speed" \
  "Daily station prices against daily costs."
issue phase-3 "Standard errors: clustered or Conley (spatial)" \
  "Nearby stations share shocks. Cluster level or Conley distance cutoff is pre-registered (#$PREREG)."
issue phase-3 "Multiple-testing correction" \
  "Several competition measures, fuels and mechanisms are tested. Method (e.g. Holm or Benjamini-Hochberg) and family of tests are pre-registered (#$PREREG)."
issue phase-3 "Mechanism tests: search vs coordination vs costs" \
  "Consider a throughput proxy: inventory effects may correlate with competition."
issue phase-3 "Endogeneity: area controls and within-local-authority comparisons" \
  "Describe results as associations unless there is a credible source of variation."

echo "Phase 3b: Who leads, who follows (optional)"
issue "phase-3b,optional" "Spatial event study of price cuts between neighbours" \
  "Probability rivals within 1/3/5 miles cut within 6/12/24 hours, vs distant stations."
issue "phase-3b,optional" "Who moves first: supermarkets vs others" \
  "Informs the tacit-coordination explanation."
issue "phase-3b,optional" "Check for price cycles" \
  "Regular cycles would change how pass-through is measured."

echo "Phase 4: Write-up and polish"
issue phase-4 "Report: executive summary with headline chart" \
  "The answer in the first paragraph."
issue phase-4 "Report: approach, findings, limitations, implications" \
  "Plain English first, equations second."
issue phase-4 "Headline-style chart titles that state the finding" \
  "A finding, not a label."
issue phase-4 "One-command rebuild of every figure (Makefile or script)" \
  "From raw data to every figure."
issue phase-4 "Data dictionary for every variable" \
  "Builds on docs/SOURCES.md."
issue "phase-4,optional" "Interactive station map on GitHub Pages" \
  "Stations coloured by price or competition."
issue phase-4 "Polish README (question, answer, chart) and pin the repo" \
  "Lead with the question, the answer and the headline chart."

echo "Done."
