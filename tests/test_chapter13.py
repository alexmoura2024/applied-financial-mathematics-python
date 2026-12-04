import pytest
from financial_platform.chapter13 import *
@pytest.mark.parametrize('d,k,g,expected',[(5,.12,.05,500/7),(5,.13,.05,62.5),(4.2,.1,.05,84),(0,.1,.03,0),(3,.1,.04,50)])
def test_gordon(d,k,g,expected): assert gordon_growth(d,k,g)==pytest.approx(expected)
@pytest.mark.parametrize('d,k,g',[(1,.05,.05),(1,.04,.05),(-1,.1,.05),(1,.1,-1)])
def test_invalid(d,k,g):
    with pytest.raises(ValueError): gordon_growth(d,k,g)
def test_ddm(): assert multistage_ddm([2,3],.1,.04)==pytest.approx(47.272727272727)
def test_fcff(): assert fcff(20,.25,4,6,2)==11
def test_fcfe(): assert fcfe(12,4,6,2,1)==9
def test_wacc(): assert wacc(60,40,.12,.06,.25)==pytest.approx(.09)
def test_wacc_no_tax(): assert wacc(60,40,.12,.06,0)==pytest.approx(.096)
def test_ev(): assert enterprise_value([10,12,14],.09,.03)==pytest.approx(215.666470274668)
def test_equity(): assert equity_value(215.66647,40,5)==pytest.approx(180.66647)
def test_sensitivity(): assert sensitivity_matrix([10,12,14],[.1],[.03,.1])[0]==(pytest.approx(184.297520661157),None)
def test_empty():
    with pytest.raises(ValueError): enterprise_value([], .1,.03)
def test_negative_dividend():
    with pytest.raises(ValueError): multistage_ddm([-1,2],.1,.03)
def test_weights():
    with pytest.raises(ValueError): wacc(0,0,.1,.05,.2)
