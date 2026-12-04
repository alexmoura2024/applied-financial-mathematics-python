import math
import pytest
from financial_platform import chapter09 as m
import numpy_financial as npf

@pytest.mark.parametrize('k',[-.5,0,.08,.12,.2,1.0])
@pytest.mark.parametrize('f',[[-195000,50000,55000,60000,65000,105000],[100,-30,-20],[-100,300,-220],[0,100,0]])
def test_npv(f,k):
    assert m.npv(f,k)==pytest.approx(npf.npv(k,f))
    r=m.audit(f,k)
    assert r['verified'] and r['rows'][0]['discount_factor']==1
    assert sum(x['present_value'] for x in r['rows'])==pytest.approx(r['npv'])

@pytest.mark.parametrize('k',[0,.1,-.2])
def test_increment(k):
    r=m.compare_projects([-100,45,45,45],[-160,70,70,70],k)
    assert r['incremental']==(-60,25,25,25)
    assert r['npv_b']-r['npv_a']==pytest.approx(r['incremental_npv'])
    e=m.equivalent_annual_value([-100,45,45,45],k)
    assert m.npv([0,e,e,e],k)==pytest.approx(r['npv_a'])

def test_variable():
    assert m.variable_npv([-100,60,72],[.1,.2])==pytest.approx(100/11)
    assert m.variable_npv([10],[])==10
    assert m.variable_npv([-100,60,72],[.1,.1])==pytest.approx(m.npv([-100,60,72],.1))

def test_expected():
    s=[(.25,[-100,80,80]),(.5,[-100,110,110]),(.25,[-100,140,140])]
    assert m.expected_npv(s,.12)==pytest.approx(m.npv([-100,110,110],.12))

def test_payback():
    f=[-100000,40000,40000,40000,40000]
    assert m.payback(f)==(3,2.5)
    t,p=m.payback(f,.1); assert t==4 and p==pytest.approx(3.01925,abs=1e-4)
    assert m.payback([-100,10])==(None,None)
    assert m.payback([-100,100])==(1,1)

def test_fcff():
    assert m.fcff(100000,.3,20000,35000,5000)==50000
    assert m.fcff(0,0,0,0,-10)==10

def test_sensitivity():
    r=m.sensitivity([-195000,50000,55000,60000,65000,105000],[.08,.12,.16,.2])
    assert [y for k,y in r]==sorted([y for k,y in r],reverse=True)

def test_export(tmp_path):
    import csv
    p=m.export_csv(m.audit([-100,110],.1)['rows'],tmp_path/'a.csv')
    with p.open(encoding='utf-8-sig') as f: r=list(csv.DictReader(f))
    assert len(r)==2 and r[0]['period']=='0'

@pytest.mark.parametrize('f,k',[([],0),([True,1],.1),([1,float('nan')],.1),([1],-1),([1],float('inf'))])
def test_bad_npv(f,k):
    with pytest.raises(ValueError): m.npv(f,k)

@pytest.mark.parametrize('fun,args',[(m.variable_npv,([1,2],[])),(m.compare_projects,([1],[1,2],.1)),(m.equivalent_annual_value,([1],.1)),(m.sensitivity,([1],[])),(m.expected_npv,([],0)),(m.expected_npv,([(.4,[1]),(.5,[2])],0)),(m.expected_npv,([(.5,[1]),(.5,[1,2])],0)),(m.expected_npv,([(-1,[1]),(2,[2])],0)),(m.payback,([100,-100],0)),(m.payback,([-100,-1,200],0)),(m.fcff,(1,1.1,0,0,0)),(m.fcff,(1,.1,-1,0,0)),(m.export_csv,([], 'unused.csv'))])
def test_invalid(fun,args):
    with pytest.raises(ValueError): fun(*args)
