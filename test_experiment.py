import pandas as pd
import pytest
from experiment import simulate,analyze,coverage_simulation

def test_seed_reproduces_assignment_and_outcomes():
    pd.testing.assert_frame_equal(simulate(seed=4),simulate(seed=4))

def test_duplicate_users_rejected():
    x=simulate(100);x.loc[1,'user_id']=x.loc[0,'user_id']
    with pytest.raises(ValueError,match='one row'):analyze(x)

def test_no_effect_has_zero_interval_center_on_equal_arms():
    x=simulate(200);x.treatment=[0]*100+[1]*100;x.converted=[0]*90+[1]*10+[0]*90+[1]*10
    r=analyze(x,resamples=100)
    assert r['absolute_effect']==0 and r['normal_ci95'][0]<0<r['normal_ci95'][1]
    assert r['decision']=='inconclusive / investigate'

def test_simulated_fixed_horizon_coverage_is_reasonable():
    r=coverage_simulation(repeats=1000)
    assert .90<r['empirical_ci_coverage']<.99
    assert .01<r['empirical_null_rejection_rate']<.10
