import math
import pytest
from financial_platform.chapter05 import annual_payment_rate
from financial_platform.chapter01 import implied_rate
@pytest.mark.parametrize('net',[100.,1e15,1e100])
@pytest.mark.parametrize('direction',[-1,0,1])
def test_close_single_payment(net,direction):
    payment=math.nextafter(net, math.inf if direction>0 else 0.) if direction else net
    r=annual_payment_rate(net,[(365,payment)])
    assert r==implied_rate(net,payment,1)
    assert (r>0)-(r<0)==direction
