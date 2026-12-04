"""Execute all companion scripts and notebooks in an isolated temporary copy."""
from pathlib import Path
import csv, os, shutil, subprocess, sys, tempfile, time
from nbclient import NotebookClient
import nbformat
ROOT = Path(__file__).resolve().parents[1]

def main():
    out = ROOT / 'validation'
    out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='matfin-') as tmp:
        work = Path(tmp)/'repo'
        shutil.copytree(ROOT, work, ignore=shutil.ignore_patterns('.git','validation','__pycache__','.pytest_cache','outputs','*.pyc'))
        env = {**os.environ, 'PYTHONPATH':str(work),'MPLBACKEND':'Agg','OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1'}
        os.environ.update({k:env[k] for k in ('MPLBACKEND','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','PYTHONPATH')})
        rows = []
        def record(row, detail):
            rows.append(row)
            (out/(row[1].replace('/','_')+'.log')).write_text(detail,encoding='utf-8')
            with (out/'results.csv').open('w',newline='',encoding='utf-8') as f:
                w=csv.writer(f); w.writerow(['kind','path','status','code_cells','seconds']); w.writerows(rows)
            print(row,flush=True)
        for p in sorted((work/'examples').rglob('*.py'))+sorted((work/'figures').glob('generate*.py')):
            name=str(p.relative_to(work)); t=time.monotonic()
            try:
                cp=subprocess.run([sys.executable,str(p)],cwd=work,env=env,capture_output=True,text=True,timeout=90)
                status='PASS' if cp.returncode==0 else 'FAIL'; detail=(cp.stdout+'\n'+cp.stderr)[-12000:]
            except Exception as e: status='FAIL'; detail=str(e)
            record(('script',name,status,'',round(time.monotonic()-t,2)),detail)
        for p in sorted(work.rglob('*.ipynb')):
            name=str(p.relative_to(work)); t=time.monotonic(); n=nbformat.read(p,as_version=4); count=sum(c.cell_type=='code' for c in n.cells)
            try:
                nbformat.validate(n)
                NotebookClient(n,timeout=90,kernel_name='python3',resources={'metadata':{'path':str(work)}},allow_errors=False).execute()
                status='PASS'; detail='Completed in a fresh Jupyter kernel.'
            except Exception as e: status='FAIL'; detail=str(e)
            record(('notebook',name,status,count,round(time.monotonic()-t,2)),detail)
        return int(any(r[2]!='PASS' for r in rows))
if __name__=='__main__': raise SystemExit(main())
