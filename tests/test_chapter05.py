import pytest
from datetime import date, timedelta
from financial_platform.chapter05 import *
from financial_platform.chapter01 import CashFlow, net_present_value, future_value

@pytest.mark.parametrize('method,expected',zip(METHODS,[10000/1.072,9280,10000/1.024**3,10000*.976**3]))
def test_four_methods(method,expected):
    assert discounted_value(10000,.024,3,method)==pytest.approx(expected)

@pytest.mark.parametrize('method',METHODS)
def test_zero(method):
    assert discounted_value(10000,.024,0,method)==pytest.approx(10000)
    assert discounted_value(10000,0,10,method)==pytest.approx(10000)

@pytest.mark.parametrize('args',[(0,.01,1,'rational_simple'),(1,-.01,1,'rational_simple'),(1,.1,-1,'rational_simple'),(1,.5,2,'commercial_simple'),(1,1,1,'commercial_compound'),(1,.1,1,'unknown'),(1,float('nan'),1,'rational_simple'),(1,.1,float('inf'),'rational_simple')])
def test_bad_inputs(args):
    with pytest.raises(ValueError): discounted_value(*args)

@pytest.mark.parametrize('n',[1,3,18])
def test_equivalence(n):
    d=.024; i=simple_interest_equivalent(d,n)
    assert discounted_value(10000,i,n,'rational_simple')==pytest.approx(discounted_value(10000,d,n,'commercial_simple'))
    assert discounted_value(10000,.03,n,'rational_compound')==pytest.approx(discounted_value(10000,.03/1.03,n,'commercial_compound'))

start=date(2026,1,5)
base=dict(face=100000, periods=3, start=start,end=start+timedelta(days=90))
A=dict(base,name='A',method='rational_compound',rate=.02,fee=900)
B=dict(base,name='B',method='commercial_simple',rate=.018,fee=300)
def test_ranking():
    rows=rank_proposals([A,B]); assert [r['name'] for r in rows]==['B','A']
    assert rows[0]['net']==pytest.approx(94300)
    assert rows[1]['net']==pytest.approx(100000/1.02**3-900)
    assert rows[0]['annual_rate']==pytest.approx((100000/94300)**(365/90)-1)
    assert rows[0]['cost']==pytest.approx(5700)
@pytest.mark.parametrize('patch',[{'face':50000},{'periods':2},{'start':start+timedelta(days=1)},{'end':start+timedelta(days=91)}])
def test_incomparable(patch):
    with pytest.raises(ValueError): rank_proposals([A,dict(B,**patch)])
@pytest.mark.parametrize('patch',[{'fee':-1},{'tax':-1},{'fee':100000},{'end':start},{'periods':0}])
def test_invalid_proposals(patch):
    with pytest.raises(ValueError): evaluate_proposal(**dict(A,**patch))
def test_export(tmp_path):
    import csv
    p=tmp_path/'r.csv'; export_comparison(rank_proposals([A,B]),p)
    with p.open() as f: rows=list(csv.DictReader(f))
    assert rows[0]['name']=='B' and float(rows[0]['net'])==pytest.approx(94300)
@pytest.mark.parametrize('net,payments',[(960,[(30,480),(60,530)]),(100,[(365,90)]),(100,[(365,100)]),(100,[(365,110)])])
def test_root(net,payments):
    r=annual_payment_rate(net,payments)
    assert abs(sum(p/(1+r)**(d/365) for d,p in payments)-net)<1e-8
@pytest.mark.parametrize('net,payments',[(0,[(30,1)]),(1,[]),(1,[(0,1)]),(1,[(30,0)]),(1,[(30,-1)])])
def test_bad_root(net,payments):
    with pytest.raises(ValueError): annual_payment_rate(net,payments)
def test_cashflow_equivalence():
    pv=net_present_value([CashFlow(1,12000),CashFlow(2,18000)],.02)
    assert future_value(pv,.02,1.5)==pytest.approx(29942.06,abs=.005)
