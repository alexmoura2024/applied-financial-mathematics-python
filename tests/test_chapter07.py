import math
import pytest
from financial_platform import chapter07 as a
from financial_platform.chapter01 import CashFlow

@pytest.mark.parametrize('i',[-.2,0,1e-12,.01,.2])
@pytest.mark.parametrize('n',[1,6,24])
def test_factors(i,n):
    assert a.pv_factor(n,i)==pytest.approx(sum((1+i)**(-t) for t in range(1,n+1)),rel=1e-12)
    assert a.fv_factor(n,i)==pytest.approx(sum((1+i)**t for t in range(n)),rel=1e-12)
    assert a.fv_factor(n,i)==pytest.approx(a.pv_factor(n,i)*(1+i)**n,rel=1e-12)

@pytest.mark.parametrize('timing',['ordinary','due'])
@pytest.mark.parametrize('c',[0,3])
@pytest.mark.parametrize('i',[-.03,0,.012])
def test_schedule(timing,c,i):
    r=a.level_summary(800,6,i,timing=timing,deferral=c)
    first=c+(timing=='ordinary')
    assert [x['period'] for x in r['rows']]==list(range(first,first+6))
    assert r['pv']==pytest.approx(sum(800*(1+i)**(-t) for t in range(first,first+6)))
    assert r['focal_value']==pytest.approx(r['pv']*(1+i)**(6+c))
    assert a.payment_for_loan(r['pv'],i,6,timing=timing,deferral=c)==pytest.approx(800)

@pytest.mark.parametrize('i,g',[(.01,.004),(.01,.01),(.01,.01000000000001),(-.1,.03),(.08,-.99),(.01,.02)])
def test_growth(i,g):
    assert a.growing_pv(1000,i,g,12)==pytest.approx(sum(1000*(1+g)**(t-1)/(1+i)**t for t in range(1,13)),rel=1e-12)

@pytest.mark.parametrize('i',[-.2,0,.0221854665,.3])
def test_inverse(i):
    L=a.level_pv(1150,i,12)
    r=a.implied_rate(L,1150,12)
    assert r==pytest.approx(i,abs=1e-10)
    assert abs(a.level_pv(1150,r,12)-L)<1e-8

def test_perpetuity():
    assert a.perpetuity_pv(1200,.08,growth=.025)==pytest.approx(1200/.055)
    assert a.perpetuity_pv(1200,.08)==15000

@pytest.mark.parametrize('fn,args,kwargs',[(a.pv_factor,(True,.01),{}),(a.fv_factor,(2,-1),{}),(a.level_schedule,(500,2),{'timing':'bad'}),(a.level_pv,(100,.01,2),{'deferral':-1}),(a.payment_for_loan,(100,.01,0),{}),(a.growing_pv,(100,.01,-1,3),{}),(a.perpetuity_pv,(100,.05),{'growth':.05}),(a.implied_rate,(100,100,1),{'timing':'due'}),(a.implied_rate,(1,100,1),{'lower':0,'upper':1}),(a.evaluate_flows,([CashFlow(1.5,100)],.01),{}),(a.level_summary,(500,0,.01),{})])
def test_invalid(fn,args,kwargs):
    with pytest.raises(ValueError):fn(*args,**kwargs)

def test_signed_flows_and_export(tmp_path):
    r=a.evaluate_flows([CashFlow(0,-100),CashFlow(2,150)],.1,focal_date=2)
    assert r['pv']==pytest.approx(-100+150/1.1**2)
    assert r['focal_value']==pytest.approx(29)
    p=a.export_schedule(r['rows'],tmp_path/'schedule.csv')
    assert 'discount_factor' in p.read_text(encoding='utf-8-sig')

def test_zero_periods():
    assert a.pv_factor(0,.1)==a.fv_factor(0,.1)==a.growing_pv(100,.1,.2,0)==a.level_pv(100,.1,0)==0
