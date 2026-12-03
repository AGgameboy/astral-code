"""Seeded Chromium turn-engine comparison, with no forced battle outcomes."""
import argparse
import csv
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright
from check_schedule import BOOT, Quiet, open_page

PLAY = """async({seed,mode,stage})=>{
  let rng=seed;
  Math.random=()=>{rng=(1664525*rng+1013904223)>>>0;return rng/2**32;};
  const wall=performance.now(), before={gold:S.gold,ore:materialCount(1),dust:materialCount('dust'),energy:trialNow().energy};
  questMode=mode;
  screen='stage';
  gatherElement=1;
  await trialStart(stage,mode);
  if (!B || B.n!==stage) throw new Error('Entry');
  const cost=before.energy-S.trial137.energy;
  let turns=0, seconds=0;
  while (B && turns<60) {
    if (B.intermission) {nextRaidWave();continue;}
    if (B.finished) break;
    const slot=B.slots.findIndex((_,i)=>canPlace(i,5));
    if (slot<0 || !place([0,1,2,3,4],slot)) throw new Error('Placement');
    seconds+=turnSeconds();
    turns++;
    await resolve();
  }
  if (B?.finished && !B.intermission) await new Promise(resolve=>setTimeout(resolve,5));
  const label=document.getElementById('result-title')?.textContent;
  const outcome=label==='勝利'?'win':label==='敗北'?'loss':'cap';
  return {outcome,turns,nominal_seconds:seconds,runner_ms:Math.round(performance.now()-wall),cost,
    gold:S.gold-before.gold,ore:materialCount(1)-before.ore,dust:materialCount('dust')-before.dust};
}"""


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('site',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    modes=[('new',1,7,1),('mid',25,9,2),('trained',50,12,3)]
    rows=[]
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(args.site.resolve()))) as server,sync_playwright() as p:
        Thread(target=server.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{server.server_port}/trial-137/'
        browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        for team,level,raid,gather in modes:
            for mode,stage in [('raid',raid),('gather',gather)]:
                for seed in (7,19,37):
                    with browser.new_context(viewport={'width':390,'height':844},reduced_motion='reduce') as context:
                        init=BOOT.split('window.fixedWall')[0].replace('levels:{},stage:5',f'levels:{{0:{level},4:{level},8:{level},12:{level}}},stage:40,trialRaidProgress:{{1:6}}')
                        context.add_init_script(init)
                        page=open_page(context,url,None)
                        row=dict(team=team,level=level,mode=mode,stage=stage,seed=seed,**page.evaluate(PLAY,dict(seed=seed,mode=mode,stage=stage)))
                        assert row['cost']==(8 if mode=='raid' else 5)
                        if row['outcome']!='win':
                            assert row['gold']==row['ore']==row['dust']==0
                        rows.append(row)
                        print(row,flush=True)
        browser.close()
    with args.output.open('w',newline='') as file:
        writer=csv.DictWriter(file,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


if __name__=='__main__':
    main()
