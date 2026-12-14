"""User-randomized synthetic A/B analysis with explicit fixed-horizon inference."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from scipy.stats import chisquare,norm


def simulate(n=10000,seed=42,p_control=.10,p_treatment=.115):
    rng=np.random.default_rng(seed);group=rng.integers(0,2,n)
    p=np.where(group==0,p_control,p_treatment)
    return pd.DataFrame({'user_id':np.arange(n),'treatment':group,'converted':rng.binomial(1,p),
        'latency_ms':rng.lognormal(np.log(150)+.015*group,.25,n)})


def analyze(x,seed=42,resamples=5000):
    required={'user_id','treatment','converted','latency_ms'}
    if required-set(x):raise ValueError('Missing columns')
    if x.user_id.duplicated().any():raise ValueError('Expected one row per randomized user')
    if x.isna().any().any() or not x.treatment.isin([0,1]).all() or not x.converted.isin([0,1]).all():raise ValueError('Invalid experimental input')
    a=x.loc[x.treatment==0];b=x.loc[x.treatment==1]
    if min(len(a),len(b))<30:raise ValueError('At least 30 users per arm required')
    p0=a.converted.mean();p1=b.converted.mean();delta=p1-p0
    se=np.sqrt(p0*(1-p0)/len(a)+p1*(1-p1)/len(b))
    ci=[float(delta-1.96*se),float(delta+1.96*se)]
    rng=np.random.default_rng(seed)
    # For a binary outcome, binomial draws at the empirical arm rate equal the
    # nonparametric within-arm bootstrap of the sample mean distribution.
    differences=rng.binomial(len(b),p1,resamples)/len(b)-rng.binomial(len(a),p0,resamples)/len(a)
    srm=float(chisquare([len(a),len(b)],f_exp=[len(x)/2]*2).pvalue)
    latency=float(b.latency_ms.mean()-a.latency_ms.mean())
    guardrail_budget=10.0
    # Guardrail uncertainty uses independent-arm bootstrap, not point estimate only.
    lat=[]
    av=a.latency_ms.to_numpy();bv=b.latency_ms.to_numpy()
    for _ in range(1000):lat.append(rng.choice(bv,len(bv),replace=True).mean()-rng.choice(av,len(av),replace=True).mean())
    lat_ci=np.quantile(lat,[.025,.975]).tolist()
    decision='rollout candidate' if ci[0]>0 and lat_ci[1]<=guardrail_budget and srm>.01 else 'inconclusive / investigate'
    # Approximate two-sided fixed-horizon planning calculation at prespecified rate/MDE.
    baseline=.10;mde=.015;average=baseline+mde/2
    n_arm=(norm.ppf(.975)*np.sqrt(2*average*(1-average))+norm.ppf(.80)*np.sqrt(baseline*(1-baseline)+(baseline+mde)*(1-baseline-mde)))**2/mde**2
    return {'data_kind':'synthetic randomized user-level demonstration','n_control':len(a),'n_treatment':len(b),
        'control_rate':float(p0),'treatment_rate':float(p1),'absolute_effect':float(delta),
        'relative_lift':float(delta/p0) if p0 else None,'normal_ci95':ci,'bootstrap_ci95':np.quantile(differences,[.025,.975]).tolist(),
        'sample_ratio_mismatch_p':srm,'latency_difference_ms':latency,'latency_ci95':lat_ci,
        'latency_guardrail_budget_ms':guardrail_budget,'decision':decision,
        'planning_baseline':baseline,'planning_mde':mde,'approx_users_per_arm_80pct_power':int(np.ceil(n_arm))}


def coverage_simulation(repeats=500,seed=17):
    rng=np.random.default_rng(seed);true=.015;cover=[];null_reject=[]
    for _ in range(repeats):
        a=rng.binomial(5000,.10)/5000;b=rng.binomial(5000,.115)/5000
        se=np.sqrt(a*(1-a)/5000+b*(1-b)/5000);cover.append(a-b-1.96*se<=-true<=a-b+1.96*se)
        c=rng.binomial(5000,.10)/5000;d=rng.binomial(5000,.10)/5000
        se0=np.sqrt(c*(1-c)/5000+d*(1-d)/5000);null_reject.append(abs(c-d)>1.96*se0)
    return {'repeated_fixed_horizon_simulations':repeats,'empirical_ci_coverage':float(np.mean(cover)),
            'empirical_null_rejection_rate':float(np.mean(null_reject))}


def run():
    out=Path(__file__).parent/'reports';out.mkdir(exist_ok=True)
    result=analyze(simulate());result.update(coverage_simulation())
    (out/'metrics.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    text=f"""# ExperimentLab decision memo

**Synthetic demonstration only.** No real product conversion lift is claimed.

Control conversion: {result['control_rate']:.2%}; treatment: {result['treatment_rate']:.2%}.
Estimated difference: {100*result['absolute_effect']:.2f} percentage points.
Approximate normal 95% interval: [{100*result['normal_ci95'][0]:.2f}, {100*result['normal_ci95'][1]:.2f}] percentage points.
Decision under prespecified primary/latency/SRM rules: **{result['decision']}**.

## Contract

One row per independently randomized user; expected 50/50 allocation. A single final analysis is assumed. Sample-ratio mismatch triggers investigation, not an automatic correction. Conversion is the only confirmatory primary metric. Latency is a prespecified guardrail with a 10ms upper confidence-bound budget. No exploratory subgroup significance claims.

The power/MDE calculation is an approximate two-proportion normal planning formula. Intervals can be unreliable for rare events or small samples. Synthetic users are independent by construction; real experiments need logging and interference checks. Repeated peeking at fixed-horizon p-values invalidates the stated error rate. Bootstrap intervals are not a sequential-testing procedure.

Repeated simulations check fixed-horizon interval coverage and null rejection descriptively; see metrics.json. No optional-stopping correction or production experimentation platform is implemented.
"""
    (out/'DECISION_MEMO.md').write_text(text,encoding='utf-8');print(json.dumps(result,indent=2))


if __name__=='__main__':run()
