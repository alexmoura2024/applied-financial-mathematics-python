import pytest
from financial_platform.chapter13 import *
from financial_platform.chapter14 import capm

@pytest.mark.parametrize('d,k,g,v',[(5,.12,.04,62.5),(5,.15,.04,5/.11),(4.2,.13,.05,52.5)])
def test_original_gordon(d,k,g,v): assert gordon_growth(d,k,g)==pytest.approx(v)

def test_capm(): assert capm(.06,1.2,.11)==pytest.approx(.12)
def test_two_stage():
    r=valuation_breakdown([4.4,4.84,5.324],.15,.04)
    assert r['value']==pytest.approx(44.08317580340266)
    assert r['terminal_share']==pytest.approx(.7507793273174733)
@pytest.mark.parametrize('w,v',[(8,47),(-8,63)])
def test_working_capital(w,v): assert fcff(100,.30,10,25,w)==v
@pytest.mark.parametrize('tax,v',[(.3,.118),(0,.13)])
def test_original_wacc(tax,v): assert wacc(60,40,.15,.1,tax)==pytest.approx(v)
def test_bridge():
    a=audit_equity([80,90,100],.12,.03,200,50,100)
    assert a['per_share']==pytest.approx(8.789469954648528)
    assert a['terminal_share']==pytest.approx(.7916763000093463)
    assert a['residual']==pytest.approx(0,abs=1e-10)
@pytest.mark.parametrize('k,g,v',[(.1,.02,10.301652892562),(.1,.04,13.745179063361),(.12,.02,7.903698979592),(.12,.04,9.896683673469),(.14,.02,6.306504565507),(.14,.04,7.588950446291)])
def test_matrix(k,g,v): assert per_share_sensitivity([80,90,100],[k],[g],200,50,100)[0][0]==pytest.approx(v)
@pytest.mark.parametrize('n',[0,-1,float('nan')])
def test_invalid_shares(n):
    with pytest.raises(ValueError): audit_equity([80,90,100],.12,.03,200,50,n)
def test_invalid_growth(): assert per_share_sensitivity([80,90,100],[.1],[.1],200,50,100)==((None,),)
def test_zero_ev(): assert valuation_breakdown([0],.12,.03)['terminal_share'] is None
def test_fcfe(): assert fcfe(45,10,20,8,5)==32
