import numpy as np
import pytest
from financial_platform.chapter14 import *
C=[[.0484,.0044],[.0044,.01]]
MU=[.14,.08]
R=[-.12,-.04,.01,.03,.07]
def test_mean(): assert expected_return([.5,.5],MU)==pytest.approx(.11)
def test_variance(): assert portfolio_variance([.5,.5],C)==pytest.approx(.0168)
def test_volatility(): assert portfolio_volatility([.5,.5],C)==pytest.approx(.0168**.5)
def test_covariance(): assert covariance_matrix([[.02,.04],[.04,.08],[.06,.12]])==pytest.approx(np.array([[.0004,.0008],[.0008,.0016]]))
def test_single_covariance(): assert covariance_matrix([[.02],[.04],[.06]])==pytest.approx(np.array([[.0004]]))
def test_gmv(): assert minimum_variance(C)==pytest.approx([.0056/.0496,1-.0056/.0496],abs=1e-6)
@pytest.mark.parametrize('target',[.08,.10,.12,.14])
def test_target(target): assert expected_return(minimum_variance(C,MU,target),MU)==pytest.approx(target)
def test_frontier():
    f=efficient_frontier(MU,C,10)
    assert np.all(np.diff([x[1] for x in f])>=-1e-9)
    assert f[-1][0]==pytest.approx(.14)
def test_sharpe(): assert maximum_sharpe(MU,C,.03)==pytest.approx([.3125,.6875],abs=1e-6)
def test_capm(): assert capm(.03,1.2,.09)==pytest.approx(.102)
@pytest.mark.parametrize('confidence,var,es',[(.8,.04,.12),(.7,.04,.14/1.5),(.6,-.01,.08),(.95,.12,.12)])
def test_tail(confidence,var,es):
    assert historical_var(R,confidence)==pytest.approx(var)
    assert expected_shortfall(R,confidence)==pytest.approx(es)
def test_contributions(): assert sum(risk_contribution([.5,.5],C))==pytest.approx(.0168**.5)
def test_stress(): assert stress_test([.6,.4],[-.2,-.05])==pytest.approx(-.14)
@pytest.mark.parametrize('c',[[[1,2],[2,1]],[[1,0],[2,1]],[[float('nan')]]])
def test_bad_cov(c):
    with pytest.raises(ValueError): minimum_variance(c)
def test_bad_target():
    with pytest.raises(ValueError): minimum_variance(C,MU,.16)
def test_bad_weights():
    with pytest.raises(ValueError): expected_return([.5,.6],MU)
def test_bad_sharpe():
    with pytest.raises(ValueError): maximum_sharpe(MU,C,.2)
def test_zero_risk():
    with pytest.raises(ValueError): risk_contribution([.5,.5],[[0,0],[0,0]])
def test_singular_gmv(): assert portfolio_variance(minimum_variance([[1,-1],[-1,1]]),[[1,-1],[-1,1]])==pytest.approx(0)
