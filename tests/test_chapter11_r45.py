import json
import pytest
from financial_platform.chapter11 import (business_factor,daily_percent_factor,
    zero_coupon_price,compare_126bd,audit_sgs_snapshot)
@pytest.mark.parametrize('rate,days,expected',[(.12,21,1.12**(1/12)),(.14,252,1.14),(.14,0,1),(0,126,1),(-.1,252,.9)])
def test_business(rate,days,expected):
    assert business_factor(rate,days)==pytest.approx(expected)
@pytest.mark.parametrize('rate,days',[(-1,1),(float('nan'),1),(.1,-1),(.1,1.2),(.1,True)])
def test_invalid(rate,days):
    with pytest.raises(ValueError): business_factor(rate,days)
@pytest.mark.parametrize('p,expected',[(1,1.00150074012),(1.1,1.00165089555972),(0,1)])
def test_daily(p,expected):
    assert daily_percent_factor([.04,.05,.06],p)==pytest.approx(expected)
@pytest.mark.parametrize('a,p',[([-100],1),([float('inf')],1),([.05],-1)])
def test_bad_daily(a,p):
    with pytest.raises(ValueError): daily_percent_factor(a,p)
@pytest.mark.parametrize('y',[.08,.12,.16])
def test_price(y):
    assert zero_coupon_price(1000,y,252)==pytest.approx(1000/(1+y))
def test_scenarios():
    rows=compare_126bd(); assert len(rows)==4
    assert rows[0]['gross']==pytest.approx(10583.005244258364)
    assert rows[1]['gross']==pytest.approx(10613.024613530622)
    assert all(r['nature']=='SIMULATED' for r in rows)
    assert all(r['real_amount']==pytest.approx(r['gross']/(1+r['inflation'])) for r in rows)
def fixture(tmp_path):
    m=dict(series=12,unit='percent/day',start='2026-01-02',end='2026-01-03',source='BCB/SGS',url='https://api.bcb.gov.br/dados/serie/bcdata.sgs.12/dados?formato=csv&dataInicial=02/01/2026&dataFinal=03/01/2026',collected_at='2026-01-04T12:00:00Z',nature='OBSERVED')
    c=tmp_path/'test.csv';j=tmp_path/'test.json'
    c.write_text('date,value\n2026-01-02,0.05\n');j.write_text(json.dumps(m))
    return c,j,m
def test_schema(tmp_path):
    c,j,m=fixture(tmp_path); assert audit_sgs_snapshot(c,j)[1][0][1]==.05
@pytest.mark.parametrize('key,value',[('unit','percent/year'),('series',11),('nature','SIMULATED'),('collected_at','2026-01-04T12:00:00'),('source','unknown'),('url','https://example.com')])
def test_bad_meta(tmp_path,key,value):
    c,j,m=fixture(tmp_path);m[key]=value;j.write_text(json.dumps(m))
    with pytest.raises(ValueError): audit_sgs_snapshot(c,j)
@pytest.mark.parametrize('rows',['2026-01-02,0.05\n2026-01-02,0.05\n','2026-01-01,0.05\n','2026-01-02,nan\n',''])
def test_bad_rows(tmp_path,rows):
    c,j,m=fixture(tmp_path);c.write_text('date,value\n'+rows)
    with pytest.raises(ValueError): audit_sgs_snapshot(c,j)
