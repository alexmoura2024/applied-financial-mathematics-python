import math
import pytest
from financial_platform.chapter08 import implied_cost
from financial_platform.chapter07 import pv_factor, fv_factor, growing_pv

@pytest.mark.parametrize('L',[1.0,10000.0,1e10])
def test_positive_adjacent_payment(L):
    p=math.nextafter(L,math.inf)
    r=implied_cost(L,[p])
    assert r>0 and math.isclose(r,(p-L)/L,rel_tol=2e-10)

@pytest.mark.parametrize('L',[1.0,10000.0,1e10])
def test_negative_adjacent_payment(L):
    with pytest.raises(ValueError,match='No nonnegative root'):
        implied_cost(L,[math.nextafter(L,0)])

def test_split_gap():
    r=implied_cost(100.,[100.,1e-14])
    assert r>0 and math.isclose(r,1e-16,rel_tol=2e-10)

def test_equal_total():
    assert implied_cost(100,[40,60])==0

@pytest.mark.parametrize('i',[0,1e-15,-1e-15])
def test_annuity_near_zero(i):
    assert math.isclose(pv_factor(24,i),24,rel_tol=2e-14)
    assert math.isclose(fv_factor(24,i),24,rel_tol=2e-14)

def test_growing_near_equal():
    i=.01; g=math.nextafter(i,math.inf)
    assert math.isclose(growing_pv(1000,i,g,12),12000/1.01,rel_tol=1e-14)

@pytest.mark.parametrize('L,n',[(100,3),(1000,12),(123.45,24),(120000,7)])
@pytest.mark.parametrize('system',['fixed_payment','constant_principal'])
def test_zero_cost_audited_schedule(L,n,system):
    from financial_platform.chapter08 import simulate
    r=simulate(L,0,n,system=system)
    assert r['implied_rate']==r['annual_equivalent']==0
    assert math.isclose(r['pv'],L)
