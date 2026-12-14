# ExperimentLab

Fixed-horizon randomized experiment decision analysis.

A seeded **synthetic** user-randomized experiment with 10,000 users. It checks sample-ratio mismatch, computes absolute and relative effects, normal/bootstrap intervals, approximate power/MDE planning and a latency guardrail. A fixed-horizon decision rule can recommend no rollout.

Read [the decision memo](reports/DECISION_MEMO.md) and [metrics](reports/metrics.json). A separate 500-run simulation observed 95.2% interval coverage and 5.8% null rejection for the configured setting; these are simulation results, not universal calibration guarantees or business impact.

The binary-outcome bootstrap uses binomial draws at each empirical arm rate, equivalent to resampling binary observations within an arm. Latency intervals resample users independently within arms. One row per randomized user is required. The primary metric/guardrail rules are fixed before the generated result. No subgroup significance or sequential-testing validity is claimed. The analysis does not justify repeated peeking at fixed-horizon intervals.

## Reproduce locally

Requires Python 3.12 for the tested environment.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python experiment.py
.\.venv\Scripts\python -m pytest -q
```

On Linux/macOS use `.venv/bin/python`. Data downloads require internet; unit/API contract tests use local synthetic fixtures. Generated aggregate reports are committed, while raw data and executable model artifacts are generated locally.

## Verification

The main pipeline and local tests were run on 14 December 2026. The included workflow runs offline tests; its presence alone does not certify a remote CI pass. These are portfolio prototypes, not production deployments. See `reports/environment.json` for the tested runtime.
