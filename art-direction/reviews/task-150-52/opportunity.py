"""Compute conditional evidence for the two TASK-150-51 design risks."""
from collections import Counter
import csv
import gzip
import json
from pathlib import Path
import sys

from analyze import OLD_SEEDS, NEW_SEEDS


def main(root):
    output=[]
    for boss in ('orba6','zephyra6'):
        for variant in ('control',boss[:-1]):
            for policy in ('old','counter'):
                source=root/'data'/f'{boss}-{variant}-{policy}.csv.gz'
                with gzip.open(source,'rt',newline='') as f:
                    all_rows=list(csv.DictReader(f))
                for cohort,seeds in (('old30',OLD_SEEDS),('registered100',NEW_SEEDS)):
                    stats=Counter()
                    for row in all_rows:
                        if int(row['seed']) not in seeds:
                            continue
                        trace=json.loads(row['trace'])
                        events=json.loads(row['events'])
                        if boss=='orba6' and str(row['wave_reached'])=='5':
                            exposed=any(turn['wave']==4 and turn['barrier'] for turn in trace)
                            broke=(int(row['orba_wind'])+int(row['orba_sequence'])>0 if variant=='orba'
                                   else bool(json.loads(row['wave_observations'])[4]['barrier_breaks']))
                            stats['barrier_trials']+=exposed
                            stats['barrier_exposed_no_break_win']+=exposed and not broke and row['outcome']=='win'
                            stats['barrier_prevented']+=int(row['barrier_damage_prevented'])
                        if boss=='zephyra6':
                            identities=Counter(unit['element'] for unit in json.loads(row['party_effective']))
                            for turn in trace:
                                scattered=any(e[-1] and e[-1]['dispersed'] for e in turn['effects'])
                                if not scattered:
                                    continue
                                slots={}
                                for field,_,cards in turn['slots']:
                                    slots.setdefault(field,[]).extend(cards)
                                all_cards=Counter(card for cards in slots.values() for card in cards)
                                actual=[Counter(cards) for cards in slots.values()]
                                # Upper-bound proxy: same chosen panels placed in one legal field.
                                # This ignores damage modifiers and does not model the different draw sequence.
                                missed_actions=sum(identities[elem] * (int(all_cards[elem]>=2)-
                                    sum(counts[elem]>=2 for counts in actual)) for elem in range(6))
                                missed_strong=sum(identities[elem] * (int(all_cards[elem]>=4)-
                                    sum(counts[elem]>=4 for counts in actual)) for elem in range(6))
                                missed_heal=all_cards[6]//2-sum(counts[6]//2 for counts in actual)
                                stats['avoids']+=1
                                stats['avoids_with_slot_cost']+=missed_actions>0 or missed_strong>0 or missed_heal>0
                    output.append(dict(boss=boss,variant=variant,policy=policy,cohort=cohort,**stats))
    fields=['boss','variant','policy','cohort','barrier_trials','barrier_exposed_no_break_win',
            'barrier_prevented','avoids','avoids_with_slot_cost']
    with (root/'opportunity.csv').open('w',newline='') as out:
        writer=csv.DictWriter(out,fields,lineterminator='\n',restval=0)
        writer.writeheader()
        writer.writerows(output)


if __name__=='__main__':
    main(Path(sys.argv[1]))
