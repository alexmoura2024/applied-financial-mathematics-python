import math
import pytest
from financial_platform.chapter03 import *

@pytest.mark.parametrize('rate', [0,.15,-.15,1e-12,.8])
def test_round_trip(rate):
    assert equivalent_rate(equivalent_rate(rate,12,1),1,12)==pytest.approx(rate,abs=1e-14)

@pytest.mark.parametrize('m',[1,4,12,365])
def test_nominal_round_trip(m):
    assert effective_to_nominal(nominal_to_effective(.18,m),m)==pytest.approx(.18,abs=1e-14)

@pytest.mark.parametrize('i',[0,.12,-.2,1e-12])
def test_force_round_trip(i):
    assert force_to_effective(effective_to_force(i))==pytest.approx(i,abs=1e-14)

@pytest.mark.parametrize('i',[.02,.05,-.2,0])
def test_fractional(i):
    e,l=fractional_values(20000,i,5.5)
    assert e==pytest.approx(20000*(1+i)**5.5)
    assert l==pytest.approx(20000*(1+i)**5*(1+i*.5))
    assert l>=e-1e-9

@pytest.mark.parametrize('bad',[-1,-2,float('nan'),float('inf'),True])
def test_bad_rates(bad):
    with pytest.raises(ValueError): equivalent_rate(bad,12,1)

@pytest.mark.parametrize('bad',[0,-1,float('nan'),True])
def test_bad_duration(bad):
    with pytest.raises(ValueError): equivalent_rate(.1,bad,1)

@pytest.mark.parametrize('bad',[0,-1,2.5,float('inf'),True])
def test_bad_frequency(bad):
    with pytest.raises(ValueError): nominal_to_effective(.18,bad)

@pytest.mark.parametrize('fee',[-1,50000,50001,float('nan')])
def test_bad_fee(fee):
    with pytest.raises(ValueError): single_payment_cost(50000,fee,56000)

def test_comparison():
    a,b=compare_investments(50000,.011,1,.135,12,12)
    assert a==pytest.approx(57014.31,abs=.005)
    assert b==pytest.approx(56750,abs=.005)

def test_cost():
    assert single_payment_cost(50000,900,56000)==pytest.approx(56000/49100-1)
    assert single_payment_cost(50000,1500,56000)>single_payment_cost(50000,900,56000)

def test_proportional():
    assert proportional_rate(.02,1,12)==pytest.approx(.24)
    assert equivalent_rate(.02,1,12)>proportional_rate(.02,1,12)

def test_continuous_limit():
    assert nominal_to_effective(.12,1000000)==pytest.approx(force_to_effective(.12),abs=1e-8)

def test_export(tmp_path):
    import csv
    p=export_comparison(50000,tmp_path/'rates.csv')
    with p.open() as f: rows=list(csv.DictReader(f))
    assert len(rows)==2 and float(rows[0]['future_value_usd'])>float(rows[1]['future_value_usd'])
