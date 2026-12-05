"""Recompute all statistics from registered output rather than console logs."""
import csv
import gzip
import json
import math
import sys
from collections import Counter
from pathlib import Path
from statistics import median

from plan81 import STATS, PRIMARY, POLICIES, build


def load(phase,name,job):
    scenario,arm,policy,variant,experiment,arm74,arm78,stat=job
    side=arm.split('-')[1] if scenario.endswith('6') else ''
    seedset=f'{phase}-{scenario[:-1]}-{side}' if phase in ('tune','evaluate','replace') else (
        f'old-{scenario[:-1]}-{side}' if phase=='replay' else 'regression')
    with Path(f'verified-registration/{seedset}.csv').open() as stream:
        seeds=[r['seed'] for r in csv.DictReader(stream)]
    with gzip.open(f'data/{phase}-{name}.csv.gz','rt') as stream:
        rows=list(csv.DictReader(stream))
    assert [r['seed'] for r in rows]==seeds,name
    expected=dict(scenario=scenario,arm=arm,policy=policy,variant=variant,
                  experiment=experiment,arm74=arm74,arm78=arm78,raid81=stat,phase=phase)
    assert all(all(r[k]==v for k,v in expected.items()) for r in rows),name
    return rows


def write(path,rows):
    with Path(path).open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def stats(name,rows,reference=None):
    n=len(rows)
    cause=Counter(r['loss_reason'] for r in rows)
    outcome={r['seed']:r['outcome'] for r in rows}
    w=sum(value=='win' for value in outcome.values())
    z=1.95996398454
    p=w/n
    center=(p+z*z/2/n)/(1+z*z/n)
    radius=z*math.sqrt(p*(1-p)/n+z*z/4/n/n)/(1+z*z/n)
    new=[r for r in rows if r['outcome']=='loss' and reference and reference[r['seed']]=='win']
    newtime=sum(r['loss_reason']=='deadline' for r in new)
    losses=n-w
    hit=Counter()
    healing=Counter()
    guard=Counter()
    survive=0
    for row in rows:
        for event in json.loads(row['raid81_events']):
            h=event['hit']
            heal=event['heal']
            if heal:
                assert 0<=heal['applied']<=heal['capacity'] and heal['applied']<=heal['requested'],name
                healing.update(applied=heal['applied'],requested=heal['requested'])
            if h:
                hit[h['outcome']]+=1
                if h['outcome']=='hit':
                    kind='burst' if h['burst'] else 'ordinary'
                    hit[kind]+=1
                    hit[f'{kind}_raw']+=h['raw']
                    hit[f'{kind}_applied']+=h['applied']
                    for key in ('guard','weaken','erosion','ward','protection'):
                        if h[key]:
                            guard[key]+=1
                    survive+=int(h['raw']>=h['hp']>h['applied'])
    def median_for(field, test):
        vals=[int(r[field]) for r in rows if test(r)]
        return median(vals) if vals else ''
    return dict(case=name,n=n,wins=w,pct=round(100*p,2),wilson_low=round(max(0,100*(center-radius)),2),
                wilson_high=round(min(100,100*(center+radius)),2),deadline=cause['deadline'],
                ordinary_death=cause['ordinary_hp'],burst_death=cause['burst_hp'],
                flips_to_loss=len(new),flips_to_deadline=newtime,
                flips_to_win=sum(r['outcome']=='win' and reference and reference[r['seed']]=='loss' for r in rows) if reference else 0,
                deadline_hold=2*cause['deadline']>losses or 2*newtime>len(new),
                max_turn=max(int(r['consumed_turns']) for r in rows),
                win_turn_median=median_for('consumed_turns',lambda r:r['outcome']=='win'),
                win_hp_median=median_for('end_hp',lambda r:r['outcome']=='win'),
                deadline_enemy_hp_median=median_for('enemy_hp_remaining',lambda r:r['loss_reason']=='deadline'),
                final_reached=sum(bool(r['final_wave_start_hp']) for r in rows),
                attempts=sum(hit[x] for x in ('hit','bound','evaded')),
                bound=hit['bound'],evaded=hit['evaded'],ordinary=hit['ordinary'],burst=hit['burst'],
                ordinary_raw=hit['ordinary_raw'],ordinary_effective=hit['ordinary_applied'],
                burst_raw=hit['burst_raw'],burst_effective=hit['burst_applied'],guard=guard['guard'],
                weaken=guard['weaken'],erosion=guard['erosion'],ward=guard['ward'],protection=guard['protection'],
                healing_requested=healing['requested'],healing_effective=healing['applied'],
                mitigation_avoided_lethal=survive)


def outcomes(rows):
    return {r['seed']:r['outcome'] for r in rows}


def selection():
    plan=build()
    rows=[]
    controls={}
    for name,job in plan['tune'].items():
        if name.endswith('-base'):
            controls[name.removesuffix('-base')]=outcomes(load('tune',name,job))
    for name,job in plan['tune'].items():
        stem=name.split('-')[:3]
        rows.append(stats(name,load('tune',name,job),controls['-'.join(stem)]))
    write('calibration.csv',rows)
    chosen={}
    for boss in POLICIES:
        options=[]
        for stat, levels in STATS[boss].items():
            for amount in levels:
                arm=f'{boss}-{stat}-{amount}'
                samples=[r for r in rows if r['case'].endswith('-'+arm)]
                assert len(samples)==(2 if boss=='orba' else 4)
                worst=max(r['wins'] for r in samples)
                hold=any(r['deadline_hold'] for r in samples)
                options.append(((hold,worst>60,stat!='hit',worst,amount),arm))
        chosen[boss]=min(options)[1]
    lock=build(chosen)
    lock['sha256']['calibration.csv']=__import__('hashlib').sha256(Path('calibration.csv').read_bytes()).hexdigest()
    lock['selection_rule']='Exclude deadline-heavy arms when possible. Prefer all sampled policies <=30%, then normal hit, lowest maximum wins, then smaller amount.'
    Path('lock.json').write_text(json.dumps(lock,indent=2)+'\n')
    print(chosen)


def finalize():
    plan=json.loads(Path('verified-lock/lock.json').read_text())
    controls={}
    parity=[]
    for name,job in plan['replay'].items():
        rows=load('replay',name,job)
        with gzip.open(f'inputs/art-direction/reviews/task-150-78/data/eval-{name.replace("-","6-",1)}.csv.gz','rt') as stream:
            old=list(csv.DictReader(stream))
        ignored={'phase','runner_ms'}
        assert len(rows)==len(old)==400
        assert all(all(r[k]==a[k] for k in a if k not in ignored) for r,a in zip(rows,old)),name
        parity.append(dict(case=name,matches=len(rows)))
    for name,job in plan['evaluate'].items():
        if name.endswith('-base'):
            controls[name.removesuffix('-base')]=outcomes(load('evaluate',name,job))
    evaluation=[]
    for name,job in plan['evaluate'].items():
        evaluation.append(stats(name,load('evaluate',name,job),controls.get(name.rsplit('-',1)[0])))
    replacements=[]
    for name,job in plan['replace'].items():
        boss,side,*suffix=name.split('-')
        ref=f'{boss}-{side}-{PRIMARY[boss][side]}' if side in 'ab' else name
        replacements.append(stats(name,load('replace',name,job),outcomes(load('replace',ref,plan['replace'][ref]))))
    for route in plan['regression']:
        a,b=[load('regress',f'{route}-{kind}',plan['regress'][f'{route}-{kind}']) for kind in ('fixed','candidate')]
        assert all(all(x[k]==y[k] for k in x if k!='runner_ms') for x,y in zip(a,b)),route
        parity.append(dict(case=route,matches=len(a)))
    maxima=[]
    for boss in POLICIES:
        for side in 'ab':
            results=[r for r in evaluation if r['case'].startswith(f'{boss}-{side}-') and r['case'].endswith('-candidate')]
            assert len(results)==len(POLICIES[boss])
            best=max(results,key=lambda r:r['wins'])
            maxima.append(dict(boss=boss,side=side,max_policy=best['case'],max_wins=best['wins'],
                               maximum_pct=best['pct'],ceiling=best['wins']<=120,
                               deadline_hold=any(r['deadline_hold'] for r in results)))
    for name,rows in [('evaluation',evaluation),('replacement',replacements),('parity',parity),('maxima',maxima)]:
        write(f'{name}.csv',rows)
    print(*maxima,sep='\n')


if __name__=='__main__':
    {'select':selection,'final':finalize}[sys.argv[1]]()
