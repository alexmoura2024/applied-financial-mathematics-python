import math
import pytest
from financial_platform import chapter13 as a, chapter14 as b, chapter15 as c

@pytest.mark.parametrize('scale',[1e-300,1,1e300,1e308])
def test_wacc_scale(scale):
    assert a.wacc(scale,scale,.15,.1,.3)==pytest.approx(.11)
@pytest.mark.parametrize('scale',[1e-200,1e200,1e308])
def test_covariance_scale(scale):
    assert b.portfolio_variance([.5,.5],[[scale,0],[0,scale]])==pytest.approx(scale/2,rel=1e-12,abs=0)
@pytest.mark.parametrize('scale',[1e-200,1e200,1e308])
def test_scenario_scale(scale):
    r=b.scenario_summary([scale,-scale],[.5,.5])
    assert r['mean']==0 and r['std']==pytest.approx(scale,rel=1e-12,abs=0)
def test_zero_probability():
    assert b.scenario_summary([1e308,1,3],[0,.5,.5])['std']==pytest.approx(1)
def test_nonrepresentable_return():
    with pytest.raises(ValueError): b.simple_returns([1e-300,1e300])
def test_near_equal_return():
    x=math.nextafter(1e100,math.inf)
    assert b.simple_returns([1e100,x])[0]==(x-1e100)/1e100
@pytest.mark.parametrize('confidence',[.95,.99])
def test_nonrepresentable_tail(confidence):
    with pytest.raises(ValueError): b.normal_tail(0,1e308,1e308,confidence)
def test_large_es():
    assert b.expected_shortfall([-1e308]*20,.5)==pytest.approx(1e308)
@pytest.mark.parametrize('scale',[1e-200,1e200,1e308])
def test_large_convergence(scale):
    r=c.convergence_study([scale,-scale],sizes=(2,))[0]
    assert r['mean']==0 and r['standard_error']==pytest.approx(scale,rel=1e-12,abs=0)
@pytest.mark.parametrize('scale',[1e-200,1e200])
def test_summary_scaled(scale):
    r=c.summarize([scale,-scale])
    assert r['mean']==0 and r['standard_error']==pytest.approx(scale,rel=1e-12,abs=0)
