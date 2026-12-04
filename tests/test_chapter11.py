import pytest
from financial_platform.chapter11 import *
@pytest.mark.parametrize('rates,gross', [([.1,.1],12100),([.08,.12],12096),([0,0],10000),([-.1],9000)])
def test_gross(rates,gross):
    assert settle(10000,rates)['gross']==pytest.approx(gross)
@pytest.mark.parametrize('tax,fee,net',[(.15,30,11755),(.2,0,11680),(0,0,12100),(1,0,10000)])
def test_net(tax,fee,net):
    assert settle(10000,[.1,.1],tax,fee)['net']==pytest.approx(net)
@pytest.mark.parametrize('p,r,t,f',[(0,[.1],0,0),(100,[],0,0),(100,[-1],0,0),(100,[.1],1.1,0),(100,[.1],0,-1),(100,[.1],0,200)])
def test_invalid(p,r,t,f):
    with pytest.raises(ValueError): settle(p,r,t,f)
def test_real():
    assert settle(100,[.1],inflation=[.05])['real']==pytest.approx(1.1/1.05-1)
def test_indexed():
    assert indexed_rates([.04],[.05])==pytest.approx([.092])
def test_break_even():
    assert break_even_exempt(10000,[.12],.2)==pytest.approx(.096)
def test_credit():
    assert expected_credit_proceeds(11000,4000,.02)==pytest.approx(10860)
def test_loss():
    assert settle(100,[-.1],.2)['tax']==0
def test_alignment():
    with pytest.raises(ValueError): settle(100,[.1],inflation=[.05,.04])
def test_index_alignment():
    with pytest.raises(ValueError): indexed_rates([.1],[])
