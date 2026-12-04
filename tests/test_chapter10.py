import pytest
import numpy_financial as nf
from datetime import date
from financial_platform.chapter10 import *

@pytest.mark.parametrize('f',[[-100,110],[-100,80],[-100,0,121],[-120000,50000,50000,50000],[-195000,50000,55000,60000,65000,105000],[-100,100],[-100,0,0,200]])
def test_conventional(f):
    r=irr(f)
    assert r==pytest.approx(nf.irr(f),abs=1e-10)
    assert audit_irr(f,r)['relative_residual']<1e-12
    assert all_irrs(f)==pytest.approx([r],abs=1e-8)

@pytest.mark.parametrize('f,expected',[([-1000,2300,-1320],[.1,.2]),([-100,220,-121],[.1]),([-100,50,-100],[]),([100,100],[]),([-100,0,0],[])])
def test_multiple(f,expected):
    assert all_irrs(f)==pytest.approx(expected,abs=1e-6)

@pytest.mark.parametrize('f',[[],[0,0],[100,110],[-100,-10],[-100,200,-10]])
def test_invalid(f):
    with pytest.raises(ValueError): irr(f)

@pytest.mark.parametrize('finance,reinvest',[(.1,.1),(.05,.08),(0,0),(-.1,.2)])
def test_mirr(finance,reinvest):
    f=[-100,50,-10,90]
    assert mirr(f,finance,reinvest)==pytest.approx(nf.mirr(f,finance,reinvest))

def test_dates():
    assert xirr([-100,121],[date(2025,1,1),date(2027,1,1)])==pytest.approx(.1)
    assert xirr([-100,110],[date(2025,1,1),date(2025,7,1)])==pytest.approx(1.1**(365/181)-1)

def test_cross():
    a=[-100,50]; b=[-200,170]
    r=incremental_irr(a,b)[0]
    assert r==pytest.approx(.2)
    assert npv(a,r)==pytest.approx(npv(b,r))

def test_zero_polynomial():
    with pytest.raises(ValueError): all_irrs([0,0])

def test_profile():
    assert npv_profile([-100,110],[0,.1])[0]==(0,10)
