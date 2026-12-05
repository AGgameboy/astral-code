"""Execute one frozen evaluation shard using the original browser engine."""
import argparse
import csv
import gzip
import hashlib
import json
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright
from explore85 import url,values
from runner81 import ARMS,BASE,PLAY,Quiet,STAGES,SYNTHETIC

# A single diagnostic switch suppresses Ignis's active skill while retaining
# exactly the same blind-policy decisions and lineup.
DIAGNOSTIC=PLAY.replace("blind:'blind-'+side,avoid:", "blind:'blind-'+side,asoffblind:'blind-'+side,avoid:").replace(
    "route81==='asoff', color=", "['asoff','asoffblind'].includes(route81), color=")
assert DIAGNOSTIC!=PLAY and "asoffblind:'blind-'+side" in DIAGNOSTIC and "['asoff','asoffblind'].includes(route81)" in DIAGNOSTIC


def run(browser, origins, name, config, seeds):
    boss, side, policy, rates, _, lineup, scenario, source=config
    mode,stage,_=STAGES[scenario]
    rule=DIAGNOSTIC if 'asoffblind' in policy else PLAY
    context=browser.new_context(viewport={'width':390,'height':844}, reduced_motion='reduce')
    context.add_init_script(SYNTHETIC)
    page=context.new_page()
    origin=origins[source]
    page.goto(url(origin,boss,rates))
    assert page.evaluate('async()=>await saveReady')
    output=Path(f'data/{name}.csv.gz')
    if output.exists():
        context.close()
        return
    temporary=output.with_suffix('.partial')
    changes=dict(ARMS[lineup])
    if scenario in ('normal1','normal30'):
        changes['level']=1 if scenario=='normal1' else 25
    try:
        with gzip.open(temporary,'wt',newline='',compresslevel=3) as stream:
            writer=None
            for seed in seeds:
                result=page.evaluate(rule,dict(BASE,**changes,seed=seed,mode=mode,stage=stage,policy=policy,legacy=False))
                assert result['outcome'] in ('win','loss') and result['cost']=={'raid':8,'gather':5,'normal':4}[mode]
                if scenario in ('orba6','zephyra6'):
                    final=json.loads(result['enemy_waves'])[-1]
                    assert tuple(final[k] for k in ('hit','burst','hp'))==values(boss,rates)
                    assert result['consumed_turns']<=30
                if result['outcome']=='loss':
                    assert all(not result[k] for k in ('gold','ore','dust','gem'))
                record=dict(case=name,boss=boss,side=side,policy=policy,lineup=lineup,seed=seed,**result)
                if writer is None:
                    writer=csv.DictWriter(stream,fieldnames=list(record),lineterminator='\n')
                    writer.writeheader()
                writer.writerow(record)
        temporary.replace(output)
        print(name,len(seeds),'completed',flush=True)
    finally:
        context.close()


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('shard',type=int)
    parser.add_argument('total',type=int)
    args=parser.parse_args()
    plan=json.loads(Path('verified-plan.json').read_text())
    for file,digest in plan['sha256'].items():
        assert hashlib.sha256(Path(file).read_bytes()).hexdigest()==digest,file
    def server(path):
        return ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(Path(path).resolve())))
    with server('site') as site, server('fixed') as fixed, sync_playwright() as pw:
        for httpd in (site,fixed):
            Thread(target=httpd.serve_forever,daemon=True).start()
        origins={name:f'http://127.0.0.1:{httpd.server_port}' for name,httpd in [('site',site),('fixed',fixed)]}
        browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
        entries=sorted(plan['jobs'].items(),key=lambda item:(not item[0].startswith('eval-'),item[0]))
        for name,job in entries[args.shard::args.total]:
            run(browser,origins,name,job,plan['seeds'][job[4]])
        browser.close()


if __name__=='__main__':
    main()
