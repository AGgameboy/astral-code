"""Verify assigned raw rows and generate policy, paired and safety summaries."""
import csv
import gzip
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

from explore85 import values


def read(case, config, seeds):
    with gzip.open(f'data/{case}.csv.gz','rt',newline='') as stream:
        rows=list(csv.DictReader(stream))
    assert [int(row['seed']) for row in rows]==seeds,case
    boss,side,policy,rates,_,lineup,scenario,_=config
    for r in rows:
        assert [r[k] for k in ('case','boss','side','policy','lineup')]==[case,boss,side,policy,lineup]
        if scenario in ('orba6','zephyra6'):
            final=json.loads(r['enemy_waves'])[-1]
            assert tuple(final[k] for k in ('hit','burst','hp'))==values(boss,rates)
        if 'asoffblind' in policy:
            assert all(3 not in turn['skills'] for turn in json.loads(r['trace'])),case
    return rows


def wilson(w,n):
    z=1.95996398454
    p=w/n
    middle=(p+z*z/(2*n))/(1+z*z/n)
    radius=z*math.sqrt((p*(1-p)+z*z/(4*n))/n)/(1+z*z/n)
    return round(max(0,100*(middle-radius)),2), round(min(100,100*(middle+radius)),2)


def record(name, rows):
    wins=[r for r in rows if r['outcome']=='win']
    cause=Counter(r['loss_reason'] for r in rows)
    lo,hi=wilson(len(wins),len(rows))
    hits=defaultdict(list)
    witness=[]
    total_heal=0
    no_evade=0
    full_raw_lethal=0
    full_effective_lethal=0
    for row in rows:
        events=json.loads(row['raid81_events'])
        actual=[event['hit'] for event in events if event['hit'] and event['hit']['outcome']=='hit']
        evaded=any(event['hit'] and event['hit']['outcome']=='evaded' for event in events)
        heals=sum(event['heal']['applied'] for event in events if event['heal'])
        total_heal+=heals
        for hit in actual:
            full_raw_lethal+=int(hit['raw']>=hit['maxHp'])
            full_effective_lethal+=int(hit['hp']==hit['maxHp'] and hit['applied']>=hit['hp'])
            kind='burst' if hit['burst'] else 'normal'
            hits[kind].append((hit['raw'],hit['applied']))
        if row['outcome']=='win' and actual and not evaded:
            no_evade+=1
            mitigated=next((h for h in actual if h['raw']>=h['hp']>h['applied'] and (h['guard'] or h['weaken'])),None)
            if mitigated and len(witness)<3:
                witness.append(dict(seed=row['seed'],hp=int(row['end_hp']),heal=heals,hit=mitigated))
    def med(seq):
        return median(seq) if seq else ''
    result=dict(case=name,n=len(rows),wins=len(wins),pct=round(100*len(wins)/len(rows),2),wilson_low=lo,wilson_high=hi,
                ordinary_death=cause['ordinary_hp'],burst_death=cause['burst_hp'],deadlines=cause['deadline'],
                deadline_heavy=cause['deadline']*2>len(rows)-len(wins),
                deadline_enemy_hp=med([int(r['enemy_hp_remaining']) for r in rows if r['loss_reason']=='deadline']),
                win_end_hp=med([int(r['end_hp']) for r in wins]),
                max_turns=max(int(r['consumed_turns']) for r in rows),final_no_evade_wins=no_evade,
                final_effective_heal=total_heal,raw_at_least_full=full_raw_lethal,
                effective_full_hp_death=full_effective_lethal)
    for kind in ('normal','burst'):
        samples=hits[kind]
        result.update({kind+'_hits':len(samples),kind+'_raw_median':med([x[0] for x in samples]),
                       kind+'_effective_median':med([x[1] for x in samples]),
                       kind+'_effective_max':max((x[1] for x in samples),default='')})
    return result,witness


def paired(name, first, compare):
    assert [r['seed'] for r in first]==[r['seed'] for r in compare]
    if name.endswith('candidate_vs_baseline'):
        for a,b in zip(first,compare):
            assert json.loads(a['enemy_waves'])[:-1]==json.loads(b['enemy_waves'])[:-1],name
            if a['outcome']==b['outcome']=='win':
                assert all(a[k]==b[k] for k in ('cost','gold','ore','dust','gem')),name
    new_loss=[a for a,b in zip(first,compare) if a['outcome']=='loss' and b['outcome']=='win']
    new_win=[a for a,b in zip(first,compare) if a['outcome']=='win' and b['outcome']=='loss']
    deadline=sum(r['loss_reason']=='deadline' for r in new_loss)
    return dict(case=name,n=len(first),new_wins=len(new_win),new_losses=len(new_loss),
                deadline_new_losses=deadline,deadline_heavy=2*deadline>len(new_loss))


def write(name,rows):
    with Path(name+'.csv').open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def main():
    plan=json.loads(Path('verified-plan.json').read_text())
    raw={name:read(name,config,plan['seeds'][config[4]]) for name,config in plan['jobs'].items()}
    primary=[]
    diagnostic=[]
    pairs=[]
    parity=[]
    routes={}
    for name,rows in raw.items():
        if name.startswith(('eval-','diagnostic-')):
            row,witness=record(name,rows)
            (primary if name.startswith('eval-') else diagnostic).append(row)
            if witness:
                routes[name]=witness
        if name.startswith('regression-') and name.endswith('-site'):
            other=raw[name.removesuffix('-site')+'-fixed']
            assert len(rows)==len(other)==12
            assert all(all(a[k]==b[k] for k in a if k not in ('case','runner_ms')) for a,b in zip(rows,other)),name
            parity.append(dict(case=name.removesuffix('-site'),matches=12))
    for boss in ('orba','zephyra'):
        for side in 'ab':
            prefix=f'diagnostic-{boss}-{side}'
            pairs.append(paired(prefix+'-candidate_vs_baseline',raw[prefix+'-candidate'],raw[prefix+'-baseline']))
            if boss=='zephyra':
                for label in ('no-as','replacement'):
                    pairs.append(paired(prefix+'-'+label+'_vs_candidate',raw[prefix+'-'+label],raw[prefix+'-candidate']))
                other=f'eval-{boss}-{side}'
                for policy in ('avoid','stance','receive'):
                    pairs.append(paired(other+'-blind_vs_'+policy,raw[other+'-blind'],raw[other+'-'+policy]))
    maxima=[]
    for boss in ('orba','zephyra'):
        for side in 'ab':
            options=[r for r in primary if r['case'].startswith(f'eval-{boss}-{side}-')]
            winner=max(options,key=lambda row:row['wins'])
            maxima.append(dict(boss=boss,side=side,case=winner['case'],wins=winner['wins'],
                               pct=winner['pct'],ceiling=winner['wins']<=120,
                               deadline_heavy=any(r['deadline_heavy'] for r in options)))
    assert sum(r['n'] for r in primary)==5600
    assert sum(r['matches'] for r in parity)==96
    assert sum(r['n'] for r in diagnostic)==1400
    for name,rows in [('evaluation',primary),('diagnostics',diagnostic),('paired',pairs),('parity',parity),('maxima',maxima)]:
        write(name,rows)
    Path('routes.json').write_text(json.dumps(routes,indent=2)+'\n')
    print(*maxima,sep='\n')


if __name__=='__main__':
    main()
