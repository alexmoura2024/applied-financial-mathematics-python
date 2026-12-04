import math
import pytest
from financial_platform.chapter02 import accumulated_value as M, accumulation_table, export_table, plot_comparison
from financial_platform.chapter01 import implied_rate

@pytest.mark.parametrize('regime',['simple','compound'])
@pytest.mark.parametrize('n',[0,1,7,36])
def test_zero_rate(regime,n):
    assert M(1000,0,n,regime)==1000

@pytest.mark.parametrize('regime',['simple','compound'])
def test_zero_term(regime):
    assert M(1000,.02,0,regime)==1000

@pytest.mark.parametrize('n,m',[(2,3),(0,7),(12,24)])
def test_compound_composition(n,m):
    assert math.isclose(M(1000,.02,n+m),M(M(1000,.02,n),.02,m),rel_tol=1e-12)

@pytest.mark.parametrize('p,i,n,regime',[(0,.02,5,'simple'),(1000,-.1,5,'compound'),(1000,.01,1.5,'compound'),(1000,float('nan'),2,'simple'),(1000,.01,3,'bad'),(True,.02,2,'simple'),(1000,.02,-2,'simple')])
def test_invalid(p,i,n,regime):
    with pytest.raises(ValueError): M(p,i,n,regime)

def test_examples():
    assert M(40000,.02,5,'simple')==44000
    assert M(40000,.02,5)==pytest.approx(44163.232128)
    assert M(6500,.018,7,'simple')==pytest.approx(7319)
    assert round(M(6500,.018,7),2)==7364.58
    assert round(M(80000,.009,18),2)==94000.68
    assert round(implied_rate(99100,M(100000,.0155,3),3)*100,4)==1.8565

def test_exports(tmp_path):
    rows=accumulation_table(40000,.02,5)
    assert len(rows)==6 and rows[0]==(0,40000,0,0)
    assert sum(r[2] for r in rows)==pytest.approx(rows[-1][3])
    assert export_table(rows,tmp_path/'table.csv').read_text().startswith('period,balance,period_interest,total_interest')
    fig,_=plot_comparison(40000,.02,5,tmp_path/'chart.png')
    assert (tmp_path/'chart.png').stat().st_size>0
    import matplotlib.pyplot as plt
    plt.close(fig)

def test_simple_not_composable():
    assert M(1000,.02,5,'simple') < M(M(1000,.02,2,'simple'),.02,3,'simple')
