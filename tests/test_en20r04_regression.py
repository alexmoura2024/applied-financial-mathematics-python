import math
from datetime import date,timedelta
import pytest
from financial_platform.chapter10 import irr,xirr,mirr
from financial_platform.chapter11 import daily_percent_factor
from financial_platform.chapter12 import forward_rate

@pytest.mark.parametrize('direction',[0,math.inf])
@pytest.mark.parametrize('term',[1,3])
def test_irr_adjacent(direction,term):
    p=1000.; f=math.nextafter(p,direction)
    want=math.expm1(math.log1p((f-p)/p)/term)
    assert irr([-p]+[0]*(term-1)+[f])==pytest.approx(want,rel=1e-14,abs=0)

@pytest.mark.parametrize('direction',[0,math.inf])
def test_xirr_adjacent(direction):
    p=1000.; f=math.nextafter(p,direction); d=date(2026,1,1)
    want=math.expm1(math.log1p((f-p)/p)*365/180)
    assert xirr([-p,f],[d,d+timedelta(days=180)])==pytest.approx(want,rel=1e-14,abs=0)
    assert mirr([-p,f],.1,.1)==pytest.approx((f-p)/p,rel=1e-14,abs=0)

@pytest.mark.parametrize('raw,p',[(-100,0),(-100,.5),(-101,0),(-60,2),(1e308,1e308)])
def test_daily_invalid(raw,p):
    with pytest.raises(ValueError): daily_percent_factor([raw],p)

@pytest.mark.parametrize('direction',[0,math.inf])
def test_forward_adjacent(direction):
    a=1000.; b=math.nextafter(a,direction)
    want=math.expm1(math.log1p((a-b)/b)/2)
    assert forward_rate(a,b,2)==pytest.approx(want,rel=1e-14,abs=0)

@pytest.mark.parametrize('term',[0,-1,float('nan'),float('inf'),True])
def test_forward_bad_term(term):
    with pytest.raises(ValueError): forward_rate(1,.9,term)
