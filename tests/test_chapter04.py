from datetime import date, datetime
import math
import pytest
from financial_platform.chapter04 import (year_fraction,business_dates,dated_value,di_factor,dated_di_factor,sofr_factor)
A,B=date(2026,1,31),date(2026,3,31)
S,E=date(2026,1,5),date(2026,1,9)
H=[date(2026,1,7)]
OBS=[(date(2026,1,5),.11),(date(2026,1,6),.111),(date(2026,1,8),.112)]
F,T=date(2026,1,9),date(2026,1,13)
SOFR=[(F,.04),(date(2026,1,12),.041)]
@pytest.mark.parametrize('c,n,d',[('ACT/360',59,360),('ACT/365F',59,365),('30E/360',60,360)])
def test_fraction(c,n,d):
    assert year_fraction(A,B,c)==n/d
    assert dated_value(100000,.14,A,B,c,compound=False)==pytest.approx(100000*(1+.14*n/d))
    assert dated_value(100000,.14,A,B,c,compound=True)==pytest.approx(100000*1.14**(n/d))
@pytest.mark.parametrize('c',['ACT/360','ACT/365F','30E/360'])
def test_zero(c): assert year_fraction(A,A,c)==0
@pytest.mark.parametrize('a,b,c',[(B,A,'ACT/360'),(A,B,'bad'),('2026-01-31',B,'ACT/360'),(datetime(2026,1,31),B,'ACT/360')])
def test_invalid_dates(a,b,c):
    with pytest.raises(ValueError):year_fraction(a,b,c)
def test_february():
    assert year_fraction(date(2024,2,28),date(2024,3,1),'ACT/365F')==2/365
    assert year_fraction(date(2024,2,29),date(2024,3,31),'30E/360')==31/360
def test_business():
    assert len(business_dates(S,E,[]))==4
    assert business_dates(S,E,H)==[d for d,r in OBS]
    assert business_dates(S,E,H*2)==business_dates(S,E,H)
    assert business_dates(S,S,[])==[]
@pytest.mark.parametrize('h',[None,['2026-01-07']])
def test_holidays(h):
    with pytest.raises(ValueError):business_dates(S,E,h)
@pytest.mark.parametrize('p',[0,1,1.05,1.1,2])
def test_di(p):
    rates=[r for d,r in OBS]
    assert di_factor(rates,p)==pytest.approx(math.prod(1+p*((1+r)**(1/252)-1) for r in rates),abs=1e-13)
    assert dated_di_factor(S,E,H,OBS,p)==di_factor(rates,p)
@pytest.mark.parametrize('rates,p',[([-1],1),([float('nan')],1),([.11],-1),([-.99],1000),([.11],float('inf'))])
def test_invalid_di(rates,p):
    with pytest.raises(ValueError):di_factor(rates,p)
@pytest.mark.parametrize('rows',[OBS[:-1],OBS[::-1],OBS+[OBS[0]]])
def test_di_dates(rows):
    with pytest.raises(ValueError):dated_di_factor(S,E,H,rows)
def test_sofr():
    assert sofr_factor(F,T,[],SOFR)==pytest.approx((1+.04*3/360)*(1+.041/360),abs=1e-14)
    assert sofr_factor(F,T,[date(2026,1,12)],SOFR[:1])==pytest.approx(1+.04*4/360)
    assert sofr_factor(F,date(2026,1,11),[],SOFR[:1])==pytest.approx(1+.04*2/360)
    assert sofr_factor(F,F,[],[])==1
@pytest.mark.parametrize('rows',[SOFR[:-1],SOFR[::-1],SOFR+[SOFR[0]],[(F,-200),(date(2026,1,12),.04)]])
def test_invalid_sofr(rows):
    with pytest.raises(ValueError):sofr_factor(F,T,[],rows)
def test_sofr_weekend_start():
    with pytest.raises(ValueError):sofr_factor(date(2026,1,10),T,[],SOFR[1:])
def test_simple_domain():
    with pytest.raises(ValueError):dated_value(100,-100,A,B,'ACT/360',compound=False)
