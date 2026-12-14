# ExperimentLab decision memo

**Synthetic demonstration only.** No real product conversion lift is claimed.

Control conversion: 9.48%; treatment: 11.38%.
Estimated difference: 1.89 percentage points.
Approximate normal 95% interval: [0.70, 3.09] percentage points.
Decision under prespecified primary/latency/SRM rules: **rollout candidate**.

## Contract

One row per independently randomized user; expected 50/50 allocation. A single final analysis is assumed. Sample-ratio mismatch triggers investigation, not an automatic correction. Conversion is the only confirmatory primary metric. Latency is a prespecified guardrail with a 10ms upper confidence-bound budget. No exploratory subgroup significance claims.

The power/MDE calculation is an approximate two-proportion normal planning formula. Intervals can be unreliable for rare events or small samples. Synthetic users are independent by construction; real experiments need logging and interference checks. Repeated peeking at fixed-horizon p-values invalidates the stated error rate. Bootstrap intervals are not a sequential-testing procedure.

Repeated simulations check fixed-horizon interval coverage and null rejection descriptively; see metrics.json. No optional-stopping correction or production experimentation platform is implemented.
