import pytest
from financial_platform.chapter12 import *

@pytest.mark.parametrize('days,y',[(0,.12),(252,.12),(504,.12),(504,.14),(126,-.01)])
def test_business_day(days,y):
    assert zero_price_252(1000,days,y)==pytest.approx(1000/(1+y)**(days/252))
@pytest.mark.parametrize('days',[-1,1.5,True])
def test_invalid_days(days):
    with pytest.raises(ValueError): zero_price_252(1000,days,.12)
def test_spot():
    assert price_spot([70,70,1070],[1,2,3],[.09,.10,.11])==pytest.approx(70/1.09+70/1.1**2+1070/1.11**3)
@pytest.mark.parametrize('args',[([],[],[]),([1],[1,2],[.1]),([1,2],[2,1],[.1,.1]),([-1],[1],[.1]),([0],[1],[.1]),([1],[0],[.1]),([1],[1],[-1])])
def test_bad_spot(args):
    with pytest.raises(ValueError): price_spot(*args)
def test_interpolate():
    assert interpolate_spot(1,.1,3,.14,2)==pytest.approx(.12)
@pytest.mark.parametrize('t',[0,4,float('nan')])
def test_bad_interpolate(t):
    with pytest.raises(ValueError): interpolate_spot(1,.1,3,.14,t)
def test_dv01():
    p=bond_price(1000,.07,3,.11); d=risk_measures(1000,.07,3,.11)['modified']
    assert dv01(1000,.07,3,.11)==pytest.approx(p*d*1e-4,rel=1e-6)
    assert dv01(1000,.07,3,.11,500)==pytest.approx(500*dv01(1000,.07,3,.11))
def test_bad_quantity():
    with pytest.raises(ValueError): dv01(1000,.07,3,.11,-1)
def test_curve_shock():
    z=curve_shock([70,70,1070],[1,2,3],[.09,.1,.11],[0,.02,0])
    assert z['change']==pytest.approx(70*(1.12**-2-1.10**-2))
    p=curve_shock([70,70,1070],[1,2,3],[.09,.1,.11],[.02]*3)
    assert p['change']<z['change']<0
@pytest.mark.parametrize('h',[[0],[-2,0,0]])
def test_bad_shock(h):
    with pytest.raises(ValueError): curve_shock([70,70,1070],[1,2,3],[.09,.1,.11],h)
def test_exercise20():
    p=lambda y: bond_price(1000,.07,3,y)
    h=1e-5; y=.11
    assert p(.1)>p(y)>p(.13)
    assert abs(-(p(y+h)-p(y-h))/(2*h*p(y))-risk_measures(1000,.07,3,y)['modified'])<1e-8
    z=stress_test(1000,.07,3,y,.02)
    assert abs(z['quadratic']-z['exact'])<abs(z['linear']-z['exact'])
