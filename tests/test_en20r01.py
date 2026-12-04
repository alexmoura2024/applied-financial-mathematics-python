import math
import pytest
from financial_platform.chapter01 import implied_term, implied_rate

@pytest.mark.parametrize('rate,fv',[(.1,math.nextafter(100.,0.)),(-.1,math.nextafter(100.,math.inf)),(.1,99.999999999999),(-.1,100.000000000001)])
def test_no_negative_term_even_near_equality(rate,fv):
    with pytest.raises(ValueError): implied_term(100.,fv,rate)

@pytest.mark.parametrize('rate,fv',[(.1,math.nextafter(100.,math.inf)),(-.1,math.nextafter(100.,0.))])
def test_small_positive_term(rate,fv):
    assert implied_term(100.,fv,rate)>0
    assert implied_term(100.,fv,rate)==pytest.approx(math.log1p((fv-100)/100)/math.log1p(rate),rel=1e-13,abs=0)

@pytest.mark.parametrize('fv',[math.nextafter(100.,math.inf),math.nextafter(100.,0.)])
def test_small_nonzero_implied_rate(fv):
    assert implied_rate(100.,fv,1)==pytest.approx((fv-100)/100,rel=1e-13,abs=0)

@pytest.mark.parametrize('rate',[.1,-.1])
def test_equal_amounts_zero_term(rate):
    assert implied_term(100.,100.,rate)==0
