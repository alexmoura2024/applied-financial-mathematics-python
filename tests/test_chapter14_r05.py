import numpy as np
import pytest
from financial_platform.chapter14 import (simple_returns,normal_tail,backtest_exceptions,scenario_summary,expected_credit_loss,historical_var,expected_shortfall)

def test_returns():
    r=simple_returns([100,110,99]); assert r==pytest.approx([.1,-.1]); assert np.prod(1+r)-1==pytest.approx(-.01)
@pytest.mark.parametrize('p',[[1],[1,0],[-1,2],[1,np.nan]])
def test_bad_prices(p):
    with pytest.raises(ValueError): simple_returns(p)
@pytest.mark.parametrize('a,v,e',[(.95,16198.5362695147,20377.1280750743),(.99,23013.4787404084,26402.142203458)])
def test_normal(a,v,e):
    assert normal_tail(.0005,.02,500000,a)==pytest.approx((v,e),rel=1e-9)
def test_zero_sigma(): assert normal_tail(.01,0,100)==(-1.,-1.)
@pytest.mark.parametrize('args',[(0,-1,1,.9),(0,1,0,.9),(0,1,1,1),(0,1,1,0),(np.nan,1,1,.9)])
def test_invalid_normal(args):
    with pytest.raises(ValueError): normal_tail(*args)
def test_backtest(): assert backtest_exceptions([3,5,7,2],[4,4,7,1])=={'exceptions':2,'observations':4,'frequency':.5}
def test_misaligned():
    with pytest.raises(ValueError): backtest_exceptions([1,2],[1])
def test_scenarios(): assert scenario_summary([-30,10,50],[.2,.5,.3])==pytest.approx({'mean':14,'std':28,'prob_negative':.2})
@pytest.mark.parametrize('p',[[.1,.2],[1.1,-.1],[1],[np.nan,0]])
def test_bad_probs(p):
    with pytest.raises(ValueError): scenario_summary([1,2],p)
def test_credit(): assert expected_credit_loss(.03,.4,200000)==pytest.approx(2400)
@pytest.mark.parametrize('args',[(-.1,.4,100),(.03,1.1,100),(.03,.4,-100)])
def test_credit_bad(args):
    with pytest.raises(ValueError): expected_credit_loss(*args)
def test_empirical_tail():
    assert historical_var(-np.arange(1,21),.9)==18
    assert expected_shortfall(-np.arange(1,21),.9)==pytest.approx(19.5)
    assert historical_var(-np.arange(1,11),.85)==9
    assert expected_shortfall(-np.arange(1,11),.85)==pytest.approx(29/3)
def test_rank_boundary(): assert historical_var(-np.arange(1,26),.28)==7
