import math
import numpy as np
import pytest
from financial_platform.chapter15 import wilson_interval, productive_benchmark, simulate_productive, convergence_study

@pytest.mark.parametrize('b,n',[(0,100),(100,100),(20,100),(1,1),(1,2),(5,10)])
def test_wilson(b,n):
    l,u=wilson_interval(b,n)
    assert 0<=l<=b/n<=u<=1
    if b==0: assert u>0
    if b==n: assert l<1
    l2,u2=wilson_interval(n-b,n)
    assert l==pytest.approx(1-u2)
    assert u==pytest.approx(1-l2)

@pytest.mark.parametrize('args',[(-1,100),(101,100),(0,0),(1,1,.0),(1,1,1),(True,10),(1.5,10),(1,10.5)])
def test_wilson_bad(args):
    with pytest.raises(ValueError): wilson_interval(*args)

@pytest.mark.parametrize('rho',[-1,-.5,0,.25,1])
def test_benchmark(rho):
    b=productive_benchmark(rho)
    assert b['annual_variance']==pytest.approx(15000**2+8000**2-2*rho*15000*8000)
    assert b['mean']==pytest.approx(-100000+sum(48000/1.1**t for t in (1,2,3)))
    assert b['sd']==pytest.approx(math.sqrt(b['annual_variance']*sum(1.1**(-2*t) for t in (1,2,3))))
    x=simulate_productive(50000,rho,2026)
    assert abs(x.mean()-b['mean'])<5*b['sd']/math.sqrt(len(x))
    assert x.std(ddof=1)==pytest.approx(b['sd'],rel=.02)

@pytest.mark.parametrize('rho',[-1.01,1.01,float('nan')])
def test_invalid_corr(rho):
    with pytest.raises(ValueError): simulate_productive(20,rho)

def test_reproduce():
    assert np.array_equal(simulate_productive(100,seed=7),simulate_productive(100,seed=7))

def test_convergence():
    rows=convergence_study([-1,1,-1,1],sizes=(2,4))
    assert [r['probability_of_loss'] for r in rows]==[.5,.5]
    assert rows[1]['standard_error']<rows[0]['standard_error']
    assert rows[1]['wilson_upper']<rows[0]['wilson_upper']

def test_convergence_invalid():
    with pytest.raises(ValueError): convergence_study([1,2],sizes=(3,))
