import csv, hashlib, json
from pathlib import Path
import pytest
from financial_platform.chapter16 import brazilian_projects,audit_synthetic_macro,export_brazilian_dossier
BASE=Path('data/macro_hypothetical.csv')
@pytest.mark.parametrize('system,first,last,interest',[('fixed_payment',11001.59914874747,11001.59914874747,12019.189784969676),('constant_principal',11800,10150,11700)])
def test_credit(system,first,last,interest):
    v=brazilian_projects()['credit'][system]
    assert v['net_proceeds']==117600
    assert v['rows'][0]['payment']==pytest.approx(first)
    assert v['rows'][-1]['payment']==pytest.approx(last)
    assert v['interest']==pytest.approx(interest)
    assert v['rows'][-1]['closing']==0
    assert sum(v['outflows'][t-1]/(1+v['implied_rate'])**t for t in range(1,13))==pytest.approx(117600)
    assert all(x>0 for x in v['cash_headroom']['12000'])
@pytest.mark.parametrize('key,expected',[('npv',19897.275874635576),('npv_14',12632.442910909158),('adverse_npv',4110.559402332365)])
def test_npv(key,expected): assert brazilian_projects()['investment'][key]==pytest.approx(expected)
@pytest.mark.parametrize('key,expected',[('inflation',.01103501294),('real_return',.008867138076584),('price_12',797.1938775510205),('price_13',783.1466833737959)])
def test_fixed(key,expected): assert brazilian_projects()['fixed_income'][key]==pytest.approx(expected)
@pytest.mark.parametrize('key,expected',[('value',768060.7920160755),('equity',648060.7920160755),('per_share',64.80607920160755),('terminal_share',.8275378629072488),('residual',0)])
def test_valuation(key,expected): assert brazilian_projects()['company'][key]==pytest.approx(expected)
def test_sensitivity():
    a=brazilian_projects()['company']; m=a['sensitivity']
    assert m[1][1]==pytest.approx(a['per_share'])
    assert m[0][0]>m[1][0]>m[2][0] and m[0][2]>m[0][1]>m[0][0]
    assert a['adverse_per_share']<a['per_share']
def test_valid():
    a=audit_synthetic_macro(BASE)
    assert a['sha256']==hashlib.sha256(BASE.read_bytes()).hexdigest()
    assert a['observations']==12 and a['start']=='2025-01' and a['end']=='2025-12'
    assert a['origin'].startswith('synthetic')
@pytest.mark.parametrize('old,new',[('month,','date,'),('2025-02','2025-01'),('2025-02','2025-03'),('2025-02','2025-13'),('2025-02','0000-02'),('0.4,12.0','nan,12.0'),('0.4,12.0','inf,12.0'),('0.4,12.0','-100,12.0'),('0.4,12.0','0.4,-101'),('0.4,12.0','abc,12.0'),('0.4,12.0','0.4,12.0,99'),('2025-12,0.3,13.1\n','')])
def test_invalid(tmp_path,old,new):
    p=tmp_path/'bad.csv'; p.write_text(BASE.read_text().replace(old,new,1))
    with pytest.raises(ValueError): audit_synthetic_macro(p)
def test_dossier(tmp_path):
    result=export_brazilian_dossier(BASE,tmp_path)
    assert json.loads((tmp_path/'audit.json').read_text())['data']['sha256']==result['data']['sha256']
    rows=list(csv.DictReader((tmp_path/'indicators.csv').open()))
    assert len(rows)==5 and all(r['classification']=='hypothetical' for r in rows)
