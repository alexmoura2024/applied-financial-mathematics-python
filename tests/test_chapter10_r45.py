from datetime import date, timedelta
import pytest
from financial_platform.chapter10 import irr, all_irrs, mirr, xirr, incremental_irr, audit_irr
from financial_platform.chapter09 import npv

@pytest.mark.parametrize('f,r', [([-120000,50000,55000,60000],.17187073771127825),([-100000,45000,45000,45000],.1664874172648223),([-100000,45000,50000,55000],.22483290707911974),([-1000,0,1300],1.3**.5-1),([-100,0,81],-.1),([-100,1000],9)])
def test_r45_conventional(f,r):
    assert irr(f)==pytest.approx(r,abs=1e-12)
    assert audit_irr(f,r)['relative_residual']<1e-12

@pytest.mark.parametrize('f,roots',[([-100,230,-132],[.1,.2]),([-100,100,-100],[]),([-100,0,300,-250],[]),([-100,200,-100],[0]),([1000,-1100],[.1])])
def test_r45_candidates(f,roots):
    assert all_irrs(f)==pytest.approx(roots,abs=1e-7)

def test_r45_crossover():
    a,b=[-100,140,0],[-100,0,170]
    k=170/140-1
    assert incremental_irr(a,b)==pytest.approx([k])
    assert npv(a,k)==pytest.approx(npv(b,k))
    assert npv(b,.1)>npv(a,.1)

def test_r45_bisection_and_hidden_roots():
    f=[-120000,50000,55000,60000]
    assert npv(f,.17)>0>npv(f,.18)
    f=[-100,230,-132]
    assert npv(f,0)<0 and npv(f,.3)<0 and npv(f,.15)>0

def test_r45_mirr():
    assert mirr([-100000,45000,50000,55000],.1,.08)==pytest.approx((161488/100000)**(1/3)-1)
    assert mirr([-100,230,-132],.08,.12)==pytest.approx((257.6/(100+132/1.08**2))**.5-1)

@pytest.mark.parametrize('days',[180,365])
def test_r45_dated(days):
    d=date(2025,1,1)
    assert xirr([-1000,1100],[d,d+timedelta(days=days)])==pytest.approx(1.1**(365/days)-1)
