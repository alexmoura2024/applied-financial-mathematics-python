import math
import numpy as np
import pytest
from scipy.stats import norm
from financial_platform.chapter15 import (summarize, gbm_paths, gbm_moments,
    simulate_npv, downside_summary, antithetic_terminal)
from financial_platform.chapter09 import npv


def test_summary():
    x=summarize([2,4,6]); assert x['mean']==4
    assert x['standard_error']==pytest.approx(2/math.sqrt(3))
    assert x['upper']-4==pytest.approx(4-x['lower'])


def test_constant():
    assert summarize([7,7,7])==dict(mean=7,standard_error=0,lower=7,upper=7)

@pytest.mark.parametrize('x,c', [([1],.95),([[1,2]],.95),([1,np.nan],.95),([1,2],1),([1,2],0)])
def test_invalid_summary(x,c):
    with pytest.raises(ValueError): summarize(x,c)


def test_reproducibility():
    a=gbm_paths(100,.06,.2,1,12,100,123)
    assert np.array_equal(a,gbm_paths(100,.06,.2,1,12,100,123))
    assert a.shape==(100,13) and np.all(a>0) and np.all(a[:,0]==100)
    assert not np.array_equal(a,gbm_paths(100,.06,.2,1,12,100,124))


def test_deterministic_gbm():
    a=gbm_paths(100,.06,0,2,24,3,1)
    assert np.allclose(a,100*np.exp(.06*np.linspace(0,2,25)))


def test_gbm_analytic_mean_variance():
    m,v=gbm_moments(100,.06,.2,1)
    assert m==pytest.approx(106.18365465453596)
    assert v==pytest.approx(460.14019412434567)
    x=gbm_paths(100,.06,.2,1,1,100000,35)[:,-1]
    assert abs(x.mean()-m)<5*math.sqrt(v/len(x))
    assert x.var(ddof=1)==pytest.approx(v,rel=.035)

@pytest.mark.parametrize('args',[(0,.06,.2,1,1,2), (100,.06,-.2,1,1,2),(100,.06,.2,0,1,2),(100,.06,.2,1,0,2),(100,.06,.2,1,1,0)])
def test_invalid_gbm(args):
    with pytest.raises(ValueError): gbm_paths(*args)


def test_npv_deterministic():
    a=simulate_npv(100000,[60000,60000],np.zeros((2,2)),.1,10,12)
    assert np.allclose(a,npv([-100000,60000,60000],.1))


def test_npv_moments_and_tails():
    c=np.array([[1e8,4e7],[4e7,1e8]]); d=np.array([1/1.1,1/1.1**2])
    m=-100000+d@[60000,60000]; v=d@c@d
    a=simulate_npv(100000,[60000,60000],c,.1,100000,88)
    assert abs(a.mean()-m)<5*math.sqrt(v/len(a))
    assert a.var(ddof=1)==pytest.approx(v,rel=.03)
    r=downside_summary(a); z=norm.ppf(.95)
    assert abs(r['probability_of_loss']-norm.cdf(-m/math.sqrt(v)))<.01
    assert abs(r['var']-(-m+math.sqrt(v)*z))<700
    assert abs(r['es']-(-m+math.sqrt(v)*norm.pdf(z)/.05))<700


def test_singular_covariance():
    a=simulate_npv(0,[0,0],[[1,-1],[-1,1]],0,50,1)
    assert np.max(np.abs(a))<1e-12

@pytest.mark.parametrize('cov', [[[1,2],[2,1]],[[1,0],[1,1]],[[1]],[[1,0],[0,np.inf]]])
def test_invalid_covariance(cov):
    with pytest.raises(ValueError): simulate_npv(10,[5,5],cov,.1,10,2)


def test_invalid_npv_rate():
    with pytest.raises(ValueError): simulate_npv(1,[2],[[1]],-1,10,1)


def test_tail_convention():
    x=downside_summary([-12,-4,1,3,7],.7)
    assert x['probability_of_loss']==.4
    assert x['es']==pytest.approx((12+.5*4)/1.5)
    assert x['var']==4


def test_all_gains():
    assert downside_summary([1,2,3])==dict(probability_of_loss=0,var=-1,es=-1)


def test_antithetic():
    a=antithetic_terminal(100,.06,.2,1,50000,5)
    m,v=gbm_moments(100,.06,.2,1)
    assert abs(a.mean()-m)<5*a.std(ddof=1)/math.sqrt(len(a))
    assert a.var(ddof=1)==pytest.approx(m*m*(math.cosh(.04)-1),rel=.06)
    assert a.var(ddof=1)<v/2
    assert np.array_equal(a,antithetic_terminal(100,.06,.2,1,50000,5))


def test_antithetic_zero_vol():
    assert np.allclose(antithetic_terminal(100,.06,0,1,10,1),100*math.exp(.06))


def test_invalid_pair_count():
    with pytest.raises(ValueError): antithetic_terminal(100,.06,.2,1,1,1)
