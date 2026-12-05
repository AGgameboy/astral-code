"""Run complete 400-battle cells behind the per-boss futility gate."""
import csv
import gzip
import hashlib
import json
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright
from runner86 import run,Quiet

PLAN=Path('verified-plan.json')


def worker(name):
    plan=json.loads(PLAN.read_text())
    for file,digest in plan['sha256'].items():
        assert hashlib.sha256(Path(file).read_bytes()).hexdigest()==digest,file
    job=plan['jobs'][name]
    origin=job[-1]
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(Path(origin).resolve()))) as server, sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
        run(browser,{origin:f'http://127.0.0.1:{server.server_port}'},name,job,plan['seeds'][job[4]])
        browser.close()
    with gzip.open(f'data/{name}.csv.gz','rt',newline='') as stream:
        rows=list(csv.DictReader(stream))
    assert [int(row['seed']) for row in rows]==plan['seeds'][job[4]],name
    return sum(row['outcome']=='win' for row in rows)


def assess(pool,boss,plan):
    order=[f'eval-{boss}-{cell}' for cell in plan['orders'][boss]]
    if boss=='zephyra':
        assert order[:2]==plan['first_zephyra_pair']
        results=dict(zip(order[:2],pool.map(worker,order[:2])))
    else:
        results={}
    for name in order[len(results):]:
        if max(results.values(),default=0)>120:
            break
        results[name]=pool.submit(worker,name).result()
        print(name,results[name],'/400',flush=True)
    skipped=[name for name in order if name not in results]
    print(boss,'results',results,'not run',skipped,flush=True)
    return dict(results=results,skipped=skipped,ceiling=max(results.values())<=120 and not skipped)


def main():
    plan=json.loads(PLAN.read_text())
    with ProcessPoolExecutor(max_workers=2) as pool:
        results={boss:assess(pool,boss,plan) for boss in ('zephyra','orba')}
    both=all(x['ceiling'] for x in results.values())
    Path('gate.json').write_text(json.dumps(dict(both=both,bosses=results),indent=2)+'\n')
    if both:
        with ProcessPoolExecutor(max_workers=2) as pool:
            list(pool.map(worker,(name for name in plan['jobs'] if name.startswith('regression-'))))


if __name__=='__main__':
    main()
