import math
import numpy as np
import pytest
from financial_platform.chapter16 import (savings_plan, financing_case, investment_case,
                                         valuation_case, portfolio_case)

@pytest.mark.parametrize('annual, inflation',[(0,0),(.08,.04),(-.03,.02),(.12,-.01)])
def test_savings_closed_form(annual,inflation):
    n=24; i=(1+annual)**(1/12)-1
    b=5000*(1+i)**n+500*sum((1+i)**t for t in range(n))
    r=savings_plan(5000,[500]*n,annual,inflation)
    assert r['nominal']==pytest.approx(b)
    assert r['real']==pytest.approx(b/(1+inflation)**2)
    assert len(r['balances'])==25

@pytest.mark.parametrize('deposits',[[],[-1],[float('nan')]])
def test_bad_deposits(deposits):
    with pytest.raises(ValueError): savings_plan(5000,deposits,.08,.04)

@pytest.mark.parametrize('fee',[0,1000])
def test_financing(fee):
    r=financing_case(120000,.01,24,fee,6000)
    a,b=r['constant_principal'],r['fixed_payment']
    assert a['peak']==6200 and not a['affordable'] and b['affordable']
    assert b['peak']==pytest.approx(1200/(1-1.01**-24))
    assert a['total']==pytest.approx(135000)
    assert a['net_proceeds']==b['net_proceeds']==120000-fee
    assert a['annual_cost']>=1.01**12-1-1e-10
    if fee==0: assert b['annual_cost']==pytest.approx(1.01**12-1)

def test_budget_invalid():
    with pytest.raises(ValueError): financing_case(120000,.01,24,budget=-1)

@pytest.mark.parametrize('rate',[0,.1,.2])
def test_deterministic_investment(rate):
    r=investment_case(100000,[60000,60000],[[0,0],[0,0]],rate,100,2026)
    v=-100000+60000/(1+rate)+60000/(1+rate)**2
    assert r['npv']==pytest.approx(v) and r['mean']==pytest.approx(v)
    assert r['irr']==pytest.approx((3+math.sqrt(69))/10-1)
    assert r['var']==pytest.approx(-v) and r['es']==pytest.approx(-v)
    assert r['probability_of_loss']==int(v<0)

def test_seeded_investment():
    args=(100000,[60000,60000],[[1e8,4e7],[4e7,1e8]],.1,50000,2026)
    a=investment_case(*args); b=investment_case(*args)
    assert a==b
    assert abs(a['mean']-a['npv'])<5*a['standard_error']
    assert a['es']>=a['var']

def test_valuation():
    r=valuation_case(10000,[.1,.1],.15,30,[.04,.05],1000,.08,5,.1,.01,[10e6,12e6,14e6],60e6,40e6,.12,.06,.25,.03,5e6)
    assert r['deposit']['net']==pytest.approx(11755)
    assert r['deposit']['real']==pytest.approx(11755/10920-1)
    assert r['bond_price']==pytest.approx(sum(80/1.1**t for t in range(1,6))+1000/1.1**5)
    assert r['wacc']==pytest.approx(.09)
    ev=10e6/1.09+12e6/1.09**2+(14e6+14e6*1.03/.06)/1.09**3
    assert r['enterprise_value']==pytest.approx(ev)
    assert r['equity_value']==pytest.approx(ev-35e6)

@pytest.mark.parametrize('rho',[-.5,.2,.8])
def test_portfolio(rho):
    cov=.022*rho; c=[[.0484,cov],[cov,.01]]
    r=portfolio_case([.14,.08],c,100000,50000,2026)
    w=max(0,min(1,(.01-cov)/(.0584-2*cov)))
    assert r['weights']==pytest.approx([w,1-w],abs=1e-7)
    assert r['expected_return']==pytest.approx(.08+.06*w)
    assert r['volatility']==pytest.approx(math.sqrt(.0484*w*w+.01*(1-w)**2+2*cov*w*(1-w)))
    assert abs(r['mean']-r['expected_pnl'])<5*r['standard_error']
    assert r['es']>=r['var']

@pytest.mark.parametrize('capital,paths',[(0,100),(-1,100),(1,1),(1,True)])
def test_invalid_portfolio(capital,paths):
    with pytest.raises(ValueError): portfolio_case([.14,.08],[[.0484,.0044],[.0044,.01]],capital,paths,2026)
