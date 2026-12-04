import pytest
from financial_platform.chapter12 import *
@pytest.mark.parametrize('y',[-.1,0,.04,.08,.1,.2])
def test_roundtrip(y):
    assert yield_to_maturity(1000,.08,5,bond_price(1000,.08,5,y)) == pytest.approx(y,abs=1e-12)
@pytest.mark.parametrize('n',[1,2,5,30])
def test_zero_coupon(n):
    assert bond_price(1000,0,n,.05)==pytest.approx(1000/1.05**n)
    m=risk_measures(1000,0,n,.05)
    assert m['macaulay']==pytest.approx(n)
    assert m['convexity']==pytest.approx(n*(n+1)/1.05**2)
def test_par(): assert bond_price(1000,.08,5,.08)==pytest.approx(1000)
def test_zero_yield(): assert bond_price(1000,.08,5,0)==1400
def test_bootstrap():
    d=bootstrap_curve(1000,[.04,.05,.06],[1000]*3)
    for n,c in enumerate([.04,.05,.06],1):
        assert sum(x*y for x,y in zip(cashflows(1000,c,n),d))==pytest.approx(1000)
    assert forward_rate(*d[:2])==pytest.approx(.060606060606)
def test_derivatives():
    y=.1; h=1e-4; p=bond_price(1000,.08,5,y); a=bond_price(1000,.08,5,y-h); b=bond_price(1000,.08,5,y+h)
    m=risk_measures(1000,.08,5,y)
    assert -(b-a)/(2*h*p)==pytest.approx(m['modified'],rel=1e-6)
    assert (a+b-2*p)/(h*h*p)==pytest.approx(m['convexity'],rel=1e-6)
def test_stress():
    s=stress_test(1000,.08,5,.1,.01)
    assert abs(s['exact']-s['quadratic'])<abs(s['exact']-s['linear'])
@pytest.mark.parametrize('args',[(0,.1,2), (1000,-.1,2),(1000,.1,0)])
def test_bad(args):
    with pytest.raises(ValueError): cashflows(*args)
def test_bad_discount():
    with pytest.raises(ValueError): bootstrap_curve(1000,[.04],[0])
def test_spot(): assert spot_discount(.05,2)==pytest.approx(1/1.05**2)
