"""Extract design evidence from published TASK-150-74 runs without executing battles."""
from collections import Counter
import csv
import gzip
import json
from pathlib import Path
from statistics import median
import sys


def load(path):
    with gzip.open(path,'rt',newline='') as f:
        return list(csv.DictReader(f))


def summary(case, rows):
    n=len(rows)
    assert n
    counts=Counter()
    for row in rows:
        counts[row['loss_reason'] or 'win']+=1
        for event in json.loads(row['raid74_events']):
            if event[1]:
                counts[event[1]]+=1
        for event in json.loads(row['events']):
            if event[1]=='reserve':
                counts['reserve']+=1
                counts['omitted_attacks']+=len(event[2]['attacks'])
                counts['omitted_heal']+=event[2]['lostHeal']
    effective=json.loads(rows[0]['party_effective'])
    return dict(case=case,n=n,wins=counts['win'],deadline=counts['deadline'],ordinary_hp=counts['ordinary_hp'],
        burst_hp=counts['burst_hp'],orba_executed=counts['executed'],orba_unrealized=counts['unrealized'],
        reserve=counts['reserve'],omitted_attacks=counts['omitted_attacks'],omitted_heal=counts['omitted_heal'],
        median_end_enemy_hp_in_losses=median(int(r['enemy_hp_remaining']) for r in rows if r['outcome']=='loss')
        if counts['win']<n else '',
        party_final_affinity=' '.join(f"{u['id']}:{u['element']}:{u['affinity'][-1]}" for u in effective))


def main(source,out):
    result=[]
    for boss,sides in (('orba6','ab'),('zephyra6','abcd')):
        for side in sides:
            label=f'{boss}-{side}'
            independent=load(source/f'eval-{label}.csv.gz')
            assert len(independent)==400
            result.append(summary('independent:'+label,independent))
        for side in 'ab':
            label=f'{boss}-{side}'
            roster=load(source/f'replace-{label}.csv.gz')
            for suffix in ('','-drop3'):
                selected=[r for r in roster if r['arm']==label+suffix]
                assert len(selected)==100
                result.append(summary('replacement:'+label+suffix,selected))
            for policy in ('blind',) if boss=='orba6' else ('blind','avoid','receive' if side=='a' else 'stance'):
                name=f'{boss}-{policy}-{side}'
                sample=load(source/f'replace-{name}.csv.gz')
                assert len(sample)==100
                result.append(summary('policy:'+name,sample))
    with out.open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=list(result[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(result)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
