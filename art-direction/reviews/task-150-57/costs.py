"""Recount observed opportunities by encounter, candidate, policy, party and seed cohort."""
from collections import Counter, defaultdict
import csv
import gzip
import json
from pathlib import Path
import sys
from recount import OLD_SEEDS, NEW_SEEDS


def count_group(source, output):
    groups=defaultdict(Counter)
    for boss in ('orba6','zephyra6'):
        for variant in ('control',boss[:-1]):
            for policy in ('old','counter'):
                with gzip.open(source/'data'/f'{boss}-{variant}-{policy}.csv.gz','rt',newline='') as f:
                    for row in csv.DictReader(f):
                        seed=int(row['seed'])
                        assert seed in OLD_SEEDS or seed in NEW_SEEDS
                        cohort='old30' if seed in OLD_SEEDS else 'registered100'
                        group=groups[boss,variant,policy,row['arm'],cohort]
                        group['trials']+=1
                        trace=json.loads(row['trace'])
                        if boss=='orba6':
                            exposed=any(t['wave']==4 and t['barrier'] for t in trace)
                            group['barrier_exposed']+=exposed
                            breaks=(int(row['orba_wind'])+int(row['orba_sequence']) if variant=='orba' else
                                    sum(w['barrier_breaks'] for w in json.loads(row['wave_observations'])))
                            group['barrier_exposed_wins']+=exposed and row['outcome']=='win'
                            group['no_break_exposed_wins']+=exposed and not breaks and row['outcome']=='win'
                            group['no_break_exposed_win_with_prevented_damage']+=(
                                exposed and not breaks and row['outcome']=='win' and int(row['barrier_damage_prevented'])>0)
                        else:
                            elements=Counter(u['element'] for u in json.loads(row['party_effective']))
                            for turn in trace:
                                if not any(e[-1] and e[-1]['dispersed'] for e in turn['effects']):
                                    continue
                                placements=defaultdict(Counter)
                                for slot,_,cards in turn['slots']:
                                    placements[slot].update(cards)
                                all_cards=sum(placements.values(),Counter())
                                missed_attack=any(elements[e] and int(all_cards[e]>=2)>
                                                  sum(c[e]>=2 for c in placements.values()) for e in range(6))
                                missed_strong=any(elements[e] and int(all_cards[e]>=4)>
                                                  sum(c[e]>=4 for c in placements.values()) for e in range(6))
                                missed_heal=all_cards[6]//2>sum(c[6]//2 for c in placements.values())
                                group['avoids']+=1
                                group['avoids_with_cost']+=missed_attack or missed_strong or missed_heal
                                group['lost_attack_attributed']+=missed_attack
                                group['lost_strong_attributed']+=missed_strong
                                group['lost_heal_attributed']+=missed_heal
                                group['avoids_no_detected_cost']+=not (missed_attack or missed_strong or missed_heal)
    assert len(groups)==80 and sum(g['trials'] for g in groups.values())==5200
    observed=sum((v for k,v in groups.items() if k[1:3]==('zephyra','counter') and k[-1]=='registered100'),Counter())
    assert observed['avoids']==339 and observed['avoids_with_cost']==93
    fields=['trials','barrier_exposed','barrier_exposed_wins','no_break_exposed_wins',
            'no_break_exposed_win_with_prevented_damage','avoids','avoids_with_cost','avoids_no_detected_cost',
            'lost_attack_attributed','lost_strong_attributed','lost_heal_attributed']
    with (output/'opportunity.csv').open('w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(('boss','variant','policy','party','cohort',*fields))
        for key,values in sorted(groups.items()):
            writer.writerow((*key,*(values[k] for k in fields)))
    orba=sum((v for k,v in groups.items() if k[1:3]==('orba','counter') and k[-1]=='registered100'),Counter())
    print('Orba',dict(orba))
    print('Zephyra',dict(observed))


if __name__=='__main__':
    count_group(Path(sys.argv[1]),Path(sys.argv[2]))
