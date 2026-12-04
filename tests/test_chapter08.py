import math
import pytest
from financial_platform.chapter08 import schedule,audit,simulate,compare_scenarios,grace_balance,implied_cost

@pytest.mark.parametrize('system',['constant_principal','fixed_payment'])
@pytest.mark.parametrize('rate',[0,.005,.01,.015])
@pytest.mark.parametrize('n',[1,12,24,36])
def test_baseline(system,rate,n):
    rows=schedule(120000,rate,n,system=system)
    z=audit(rows,120000,rate)
    assert z['periods']==n and z['closing']==0
    assert z['pv']==pytest.approx(120000)
    if system=='constant_principal': assert z['interest']==pytest.approx(rate*120000*(n+1)/2)
    else: assert z['interest']==pytest.approx(n*rows[0]['payment']-120000,abs=1e-7)

@pytest.mark.parametrize('system,mode,periods,interest',[('fixed_payment','shorten_term',21,12823.7019275),('fixed_payment','reduce_payment',24,14106.45),('constant_principal','shorten_term',21,12450),('constant_principal','reduce_payment',24,13575)])
def test_extra(system,mode,periods,interest):
    z=simulate(120000,.01,24,system=system,extras={6:15000},strategy=mode)
    assert z['periods']==periods and z['interest']==pytest.approx(interest,abs=.005)
    assert z['extra']==15000 and z['pv']==pytest.approx(120000)

@pytest.mark.parametrize('system',['constant_principal','fixed_payment'])
def test_cap_extra(system):
    z=simulate(1000,.01,12,system=system,extras={1:100000,2:10})
    assert z['periods']==1 and z['closing']==0
    assert z['rows'][0]['extra']+z['rows'][0]['principal']==pytest.approx(1000)

@pytest.mark.parametrize('kwargs',[{'system':'bad'},{'strategy':'bad'},{'extras':{0:1}},{'extras':{13:1}},{'extras':{1:-1}},{'extras':{True:1}},{'extras':{1:float('nan')}}])
def test_invalid(kwargs):
    with pytest.raises(ValueError): schedule(1000,.01,12,**kwargs)

@pytest.mark.parametrize('args',[(0,.01,12),(1000,-.01,12),(1000,.01,0),(1000,.01,True),(1000,float('inf'),12)])
def test_invalid_inputs(args):
    with pytest.raises(ValueError):schedule(*args)

@pytest.mark.parametrize('mode,balance,pay',[('capitalized',51515.05,[0]*3),('interest_only',50000,[500]*3),('waived',50000,[0]*3)])
def test_grace(mode,balance,pay):
    b,p=grace_balance(50000,.01,3,mode=mode)
    assert b==pytest.approx(balance) and p==pay

def test_cost():
    z=simulate(20000,.015,12,fee=400,insurance=35)
    assert z['implied_rate']==pytest.approx(.021335,abs=1e-6)
    assert z['annual_equivalent']==pytest.approx(.2883,abs=.0001)
    assert sum(p/(1+z['implied_rate'])**t for t,p in enumerate(z['outflows'],1))==pytest.approx(19600)

def test_cost_zero(): assert implied_cost(100,[50,50])==0

def test_cost_no_root():
    with pytest.raises(ValueError):implied_cost(100,[20,30])

def test_fee():
    with pytest.raises(ValueError):simulate(1000,.01,12,fee=1000)

@pytest.mark.parametrize('field',['interest','principal','payment','extra','outflow','closing','opening','period'])
def test_corrupt(field):
    rows=schedule(120000,.01,24);rows[2][field]+=100
    with pytest.raises(ArithmeticError):audit(rows,120000,.01)

def test_comparison():
    rows=compare_scenarios(120000,.01,24,extras={6:15000})
    assert len(rows)==6
    assert all(r['pv']==pytest.approx(120000) for r in rows)
