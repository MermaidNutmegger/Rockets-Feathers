# Decisions

I use this log to explain what I chose, why I chose it and which alternatives I considered. I record later changes separately so readers can see what I decided before seeing the results.

## Pre-registration

Status: draft.

Complete every row, then commit and tag before running any estimation:

```
git tag prereg-v1
git push origin prereg-v1
```

Any change after the tag is recorded under Amendments, with the date and the reason.

### Phase 2: national asymmetric error correction model

| Item | Choice | Reason |
|---|---|---|
| Sample: dates, fuels | | |
| Primary cost measure | | |
| Alignment of daily costs to weekly prices (see D1) | | |
| ECT sign convention: which residual sign means price above equilibrium | | |
| Lag selection: criterion and maximum lag | | |
| Standard errors: Newey–West bandwidth rule | | |
| Primary Wald hypothesis (one of H1–H3 below) | | |
| Secondary hypotheses | | |
| Bootstrap: block or sieve, block length rule, replications | | |
| Outlier rules | | |
| Robustness checks, listed in advance | | |

Wald hypotheses:

- H1, short-run symmetry lag by lag: β⁺ᵢ = β⁻ᵢ for every i (joint test).
- H2, cumulative short-run symmetry: Σᵢ β⁺ᵢ = Σᵢ β⁻ᵢ.
- H3, symmetric adjustment to equilibrium: θ⁺ = θ⁻.

### Phase 3: station-level analysis

| Item | Choice | Reason |
|---|---|---|
| Zonal or centralised pricing test, and how the analysis changes if found | | |
| Primary competition measure and radius | | |
| Standard errors: cluster level, or Conley distance cutoff | | |
| Multiple-testing correction: method and family of tests | | |
| Minimum detectable effect and power calculation | | |
| Price cleaning rules | | |
| Endogeneity controls | | |

### Amendments

| Date | Change | Reason |
|---|---|---|

## Decision log

| ID | Date | Decision | Why | Alternatives considered | Status |
|---|---|---|---|---|---|
| D1 | | Align daily costs to weekly pump prices: reference-day value or trailing 7-day mean | | The option not chosen runs as a robustness check | Open |
