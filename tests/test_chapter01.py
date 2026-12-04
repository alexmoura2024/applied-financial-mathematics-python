import math
import pytest
from financial_platform.chapter01 import *

@pytest.mark.parametrize('pv,i,n', [(8000,.2,1),(18000,.011,24),(100,.0,0),(100,-.02,12),(100,.12,3)])
def test_round_trip(pv,i,n):
    fv=future_value(pv,i,n)
    assert math.isclose(present_value(fv,i,n),pv,rel_tol=1e-12)
    if n: assert math.isclose(implied_rate(pv,fv,n),i,abs_tol=1e-12)
    if i: assert math.isclose(implied_term(pv,fv,i),n,abs_tol=1e-12)

@pytest.mark.parametrize('call,args',[(future_value,(0,.1,1)),(present_value,(100,-1,1)),(future_value,(100,.1,-1)),(implied_rate,(100,100,0)),(implied_term,(100,100,0)),(future_value,(float('nan'),.1,1))])
def test_invalid(call,args):
    with pytest.raises(ValueError): call(*args)

def test_project(tmp_path):
    flows=[CashFlow(0,-8000),CashFlow(1,9600)]
    assert net_present_value(flows,.12)==pytest.approx(571.42857142857)
    assert net_present_value(flows+[CashFlow(1,-200)],.12)==pytest.approx(392.85714285714)
    assert export_cash_flows(flows,tmp_path/'flows.csv').exists()
    fig,_=plot_cash_flows(flows,tmp_path/'flows.png'); assert (tmp_path/'flows.png').exists()
    import matplotlib.pyplot as plt
    plt.close(fig)

@pytest.mark.parametrize('i,expected',[(.06,3460.24),(.10,-262.96),(.15,-4335.50)])
def test_equipment(i,expected):
    assert net_present_value([CashFlow(0,-50000)]+[CashFlow(t,20000) for t in range(1,4)],i)==pytest.approx(expected,abs=.005)
