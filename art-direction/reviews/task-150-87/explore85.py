"""Run budgeted paired searches against the frozen engine on loopback."""
import argparse
import csv
import gzip
import json
import multiprocessing as mp
import os
from collections import Counter
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path
from statistics import median
from threading import Thread

from playwright.sync_api import sync_playwright
from runner81 import ARMS, BASE, PLAY, Quiet, SYNTHETIC

POLICIES = {'orba': ('wind','nonwind','blind'), 'zephyra': ('blind','avoid','stance','receive')}
STAGE = {'orba':12,'zephyra':18}
HP = {'orba':34170,'zephyra':30820}
SEEDS = {f'{boss}-{side}':[300000019+4000000*i+7919*j for j in range(20)]
         for i,(boss,side) in enumerate((b,s) for b in POLICIES for s in 'ab')}
CELLS = {boss: [(side,policy) for side in 'ab' for policy in POLICIES[boss]] for boss in POLICIES}
CAP = {'orba':1980,'zephyra':1980}


def values(boss,rates):
    return tuple((base*rate+50)//100 for rate,base in zip(rates,(1386,1950,HP[boss])))


def url(origin,boss,rates):
    params='&raid70=zephyra-120-1-100&raid74=zephyra-fire&raid78=zephyra-power' if boss=='zephyra' else ''
    rates='-'.join(map(str,rates))
    return f'{origin}/trial-137/?growthTrial=both&raidTrial={boss}-next&raid85={boss}-{rates}&raid81Audit=1'+params


def name(boss,rates):
    return '-'.join((boss,*map(str,rates)))


def count(boss):
    return sum(len(file.read_text().splitlines()) for file in Path('data').glob(f'{boss}-*.attempts'))


def cell(job):
    boss,rates,side,policy=job
    label=f'{name(boss,rates)}-{side}-{policy}'
    output=Path(f'data/{label}.csv.gz')
    if output.exists():
        return
    assert not Path(f'data/{label}.attempts').exists(),f'incomplete previous attempt: {label}'
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(Path('site').resolve()))) as server, sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
        page=browser.new_page(viewport={'width':390,'height':844},reduced_motion='reduce')
        page.context.add_init_script(SYNTHETIC)
        page.goto(url(f'http://127.0.0.1:{server.server_port}',boss,rates))
        assert page.evaluate('async()=>await saveReady')
        temp=output.with_suffix('.partial')
        with gzip.open(temp,'wt',newline='',compresslevel=3) as stream, Path(f'data/{label}.attempts').open('x',buffering=1) as attempts:
            writer=None
            for seed in SEEDS[f'{boss}-{side}']:
                print(seed,file=attempts,flush=True)
                result=page.evaluate(PLAY,dict(BASE,**ARMS[f'{boss}6-{side}'],seed=seed,
                    mode='raid',stage=STAGE[boss],policy=f'stat-{policy}-{side}',legacy=False))
                waves=json.loads(result['enemy_waves'])
                actual=tuple(waves[-1][key] for key in ('hit','burst','hp'))
                assert actual==values(boss,rates),(label,actual,values(boss,rates))
                assert len(waves)==5 and result['outcome'] in ('win','loss') and result['consumed_turns']<=30
                assert result['cost']==8 and (result['outcome']=='win' or not any(result[key] for key in ('gold','ore','dust','gem')))
                row=dict(boss=boss,hit_pct=rates[0],burst_pct=rates[1],hp_pct=rates[2],hit=actual[0],burst=actual[1],
                         enemy_hp=actual[2],side=side,policy=policy,seed=seed,**result)
                if writer is None:
                    writer=csv.DictWriter(stream,fieldnames=list(row),lineterminator='\n')
                    writer.writeheader()
                writer.writerow(row)
        temp.replace(output)
        browser.close()


def read(boss,rates,side,policy):
    prefix=name(boss,rates)+f'-{side}-{policy}'
    with gzip.open(f'data/{prefix}.csv.gz','rt',newline='') as stream:
        rows=list(csv.DictReader(stream))
    assert [int(row['seed']) for row in rows]==SEEDS[f'{boss}-{side}']
    return rows


def summarize(boss,rates):
    cells=[]
    for side,policy in CELLS[boss]:
        rows=read(boss,rates,side,policy)
        wins=[r for r in rows if r['outcome']=='win']
        reference=read(boss,(100,100,100),side,policy) if rates!=(100,100,100) else rows
        assert all(json.loads(a['enemy_waves'])[:-1]==json.loads(b['enemy_waves'])[:-1] for a,b in zip(rows,reference))
        flips=[r for r,q in zip(rows,reference) if r['outcome']=='loss' and q['outcome']=='win']
        cause=Counter(r['loss_reason'] for r in rows)
        hits=Counter()
        healed=0
        robust=0
        for r in rows:
            event=json.loads(r['raid81_events'])
            relevant=[x['hit'] for x in event if x['hit'] and x['hit']['attempted']]
            healed+=sum(x['heal']['applied'] for x in event if x['heal'])
            for h in relevant:
                if h['outcome']=='hit':
                    hits['raw']+=h['raw']
                    hits['effective']+=h['applied']
                    hits['hit']+=1
                    hits['mitigated_lethal']+=int(h['raw']>=h['hp']>h['applied'])
            if r['outcome']=='win' and relevant and not any(h['outcome']=='evaded' for h in relevant):
                robust+=1
        end_hp=[int(r['end_hp']) for r in wins]
        deadline_hp=[int(r['enemy_hp_remaining']) for r in rows if r['loss_reason']=='deadline']
        new_deadline=sum(r['loss_reason']=='deadline' for r in flips)
        cells.append(dict(side=side,policy=policy,wins=len(wins),losses=20-len(wins),deadlines=cause['deadline'],
            ordinary_death=cause['ordinary_hp'],burst_death=cause['burst_hp'],new_losses=len(flips),
            new_deadline=new_deadline,deadline_heavy=2*cause['deadline']>20-len(wins) or 2*new_deadline>len(flips),
            win_hp_median=median(end_hp) if end_hp else None,deadline_hp_median=median(deadline_hp) if deadline_hp else None,
            wins_no_final_evade=robust,healed=healed,**hits))
    hit,burst,hp=values(boss,rates)
    max_raw=max(hit,(burst*12+5)//10 if boss=='zephyra' else burst)
    worst=max(c['wins'] for c in cells)
    robust_sides={c['side'] for c in cells if c['wins_no_final_evade']}
    # A conservative screen. The fixed parties' lowest max HP is 3510.
    eligible=0<worst<=6 and len(robust_sides)==2 and max_raw<3510 and not any(c['deadline_heavy'] for c in cells)
    return dict(boss=boss,rates=rates,values=[hit,burst,hp],maximum_wins=worst,observed_zero=worst==0,
                max_raw=max_raw,eligible_screen=eligible,cells=cells)


def run_point(boss,rates,pool):
    assert all(r%5==0 and 100<=r<=(200 if i==2 else 300) for i,r in enumerate(rates))
    label=name(boss,rates)
    summary=Path(f'data/{label}.json')
    if summary.exists():
        return json.loads(summary.read_text())
    pending=[(boss,rates,side,policy) for side,policy in CELLS[boss]
             if not Path(f'data/{label}-{side}-{policy}.csv.gz').exists()]
    assert count(boss)+20*len(pending)<=CAP[boss]
    for offset in range(0,len(pending),2):
        pool.map(cell,pending[offset:offset+2])
    point=summarize(boss,rates)
    summary.write_text(json.dumps(point,ensure_ascii=False,indent=2)+'\n')
    print(label,'max wins',point['maximum_wins'],'eligible',point['eligible_screen'],
          'trial total',count(boss),flush=True)
    return point


def search(boss):
    results={}
    with mp.get_context('spawn').Pool(2) as pool:
        def probe(rates):
            if rates in results:
                return results[rates]
            if count(boss)+20*len(CELLS[boss])>CAP[boss] and not Path(f'data/{name(boss,rates)}.json').exists():
                return None
            point=run_point(boss,rates,pool)
            results[rates]=point
            return point

        # The first live point is the approved starting point. The paired base
        # is collected immediately after, before judging deadline transitions.
        start=(200,200,150)
        first_jobs=[(boss,start,*key) for key in CELLS[boss]]
        if not Path(f'data/{name(boss,start)}.json').exists():
            assert count(boss)+40*len(CELLS[boss])<=CAP[boss]
            for offset in range(0,len(first_jobs),2):
                pool.map(cell,first_jobs[offset:offset+2])
        probe((100,100,100))
        probe(start)
        for point in ((250,250,175),(300,300,200)):
            if any(p['observed_zero'] for p in results.values()):
                break
            probe(point)
        if any(p['observed_zero'] for p in results.values()):
            coarse={'orba':[(200,175,125),(225,175,125),(250,175,125),(250,150,100),
                            (225,150,100),(200,150,100),(175,125,100),(150,125,100)],
                    'zephyra':[(200,145,125),(175,145,125),(150,145,125),
                               (150,125,100),(125,125,100),(125,100,100)]}
            for point in coarse[boss]:
                current=probe(point)
                if current and current['eligible_screen']:
                    break
            safe=[(rate,c) for rate,c in results.items() if rate!=(100,100,100) and c['max_raw']<3510]
            if safe:
                anchors=sorted(safe,key=lambda item:(not item[1]['eligible_screen'],
                        abs(item[1]['maximum_wins']-6),item[0][2]))
                for anchor,_ in anchors[:3]:
                    for axis in (0,1,2):
                        for delta in (-10,10,-5,5):
                            neighbor=list(anchor)
                            neighbor[axis]+=delta
                            if not 100<=neighbor[axis]<=(200 if axis==2 else 300):
                                continue
                            neighbor=tuple(neighbor)
                            a,b,_=values(boss,neighbor)
                            if max(a,(b*12+5)//10 if boss=='zephyra' else b)>=3510:
                                continue
                            probe(neighbor)
        candidates=[p for p in results.values() if p['eligible_screen']]
        final=min(candidates,key=lambda p:(p['rates'][2],-p['maximum_wins'],sum(p['rates'])),default=None)
        Path(f'data/{boss}-decision.json').write_text(json.dumps(dict(boss=boss,candidate=final,
            observed_zero=[p['rates'] for p in results.values() if p['observed_zero']],
            total=count(boss),points=[p['rates'] for p in results.values()]),indent=2)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('boss',choices=POLICIES)
    search(parser.parse_args().boss)
