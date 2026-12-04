import csv
import math
import pytest
from financial_platform.chapter06 import *
from financial_platform.chapter01 import CashFlow, net_present_value

@pytest.mark.parametrize('rates,expected', [([.004,.008,-.003,.006],.015049879424),([.01]*12,1.01**12-1),([-.02],-.02),([0,0],0),([.5,-.2],.2),([1e-12],1e-12)])
def test_accumulation(rates,expected):
    assert cumulative_inflation(rates)==pytest.approx(expected,abs=1e-15)
    rows=price_index(rates,1000)
    assert len(rows)==len(rates)+1
    assert rows[-1]['index']==pytest.approx(1000*(1+expected))

@pytest.mark.parametrize('rates,initial', [([],100),([-1],100),([-1.1],100),([float('nan')],100),([float('inf')],100),([True],100),([.01],0),([.01],-1),([.01],float('inf'))])
def test_bad_indices(rates,initial):
    with pytest.raises(ValueError): price_index(rates,initial)

@pytest.mark.parametrize('i,p,expected',[(.12,.06,.12/1.06-.06/1.06),(.04,.06,-.02/1.06),(.1,-.02,.12/.98),(.15,.07,.08/1.07),(0,0,0),(-.02,-.05,.03/.95),(.03,.03,0),(1e-12,0,1e-12)])
def test_fisher(i,p,expected):
    r=real_return(i,p)
    assert r==pytest.approx(expected,abs=1e-15)
    assert nominal_from_real(r,p)==pytest.approx(i,abs=1e-15)
    assert i-p-r==pytest.approx(r*p,abs=1e-15)

@pytest.mark.parametrize('i,p',[(-1,0),(0,-1),(float('nan'),0),(0,float('inf')),(True,0)])
def test_bad_rates(i,p):
    with pytest.raises(ValueError): real_return(i,p)
    with pytest.raises(ValueError): nominal_from_real(i,p)

@pytest.mark.parametrize('base',[0,1,2])
def test_deflate(base):
    y=[100000,108000,116000]; p=[100,105,112]
    a=deflate_series(y,p,base); b=deflate_series(y,[10*x for x in p],base)
    assert [r['real'] for r in a]==pytest.approx([v*p[base]/q for v,q in zip(y,p)])
    assert [r['real'] for r in a]==pytest.approx([r['real'] for r in b])
    assert a[base]['real']==pytest.approx(y[base])

@pytest.mark.parametrize('y,p,b',[([],[],0),([1],[1,2],0),([1],[0],0),([1],[-1],0),([1],[1],1),([1],[1],True),([float('nan')],[1],0)])
def test_bad_alignment(y,p,b):
    with pytest.raises(ValueError): deflate_series(y,p,b)

@pytest.mark.parametrize('r,p',[(.07,[100,105,112]),(.07,[100,105,110.25]),(0,[100,99,98]),(-.05,[100,100,100])])
def test_nominal_real_pv(r,p):
    values=[-10000,6000,6000]; out=nominal_real_pv(values,p,r)
    expected=sum(x/(1+r)**t for t,x in enumerate(values))
    assert out['real_pv']==pytest.approx(expected)
    assert out['nominal_pv']==pytest.approx(expected)
    assert out['difference']==pytest.approx(0,abs=1e-8)
    assert out['rows'][2]['nominal_factor']==pytest.approx((1+r)**2*p[2]/p[0])

@pytest.mark.parametrize('v,p,r',[([],[],0),([1],[0],0),([1],[1],-1),([1,2],[1],.05)])
def test_bad_pv(v,p,r):
    with pytest.raises(ValueError): nominal_real_pv(v,p,r)

def test_purchase_power():
    x=purchasing_power(10000,.12,.06)
    assert x['nominal_amount']==pytest.approx(11200)
    assert x['real_amount']==pytest.approx(11200/1.06)
    assert x['real_rate']==pytest.approx(.12/1.06-.06/1.06)

def test_export(tmp_path):
    rows=deflate_series([100,120],[100,110]); p=export_series(rows,tmp_path/'rows.csv')
    with p.open() as fp: out=list(csv.DictReader(fp))
    assert float(out[1]['real'])==pytest.approx(120/1.1)
    with pytest.raises(ValueError): export_series([],p)
    with pytest.raises(ValueError): export_series([{'a':1},{'b':2}],p)
