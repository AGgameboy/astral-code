"""Validate and summarize the full TASK-150-59 paired experiment."""
from collections import Counter, defaultdict
import csv
import gzip
from itertools import product
import json
from math import ceil
from pathlib import Path
from statistics import median
import sys

from analyze import OLD_SEEDS, NEW_SEEDS, FOLLOWUP_SEEDS, STAGES

COHORTS = {'old30':OLD_SEEDS,'prior100':NEW_SEEDS,'new100':FOLLOWUP_SEEDS}
POLICIES = ('old','counter','alternate')
BOSSES = {'orba6':('orba','orba-next'),'zephyra6':('zephyra','zephyra-next')}


def distribution(values):
    s=sorted(values)
    return (median(s),s[ceil(.9*len(s))-1],sum(t>20 for t in s),sum(t>30 for t in s)) if s else ('',)*4


def load(root):
    groups=defaultdict(dict)
    for source in sorted((root/'data').glob('*.csv.gz')):
        if source.name.startswith('smoke'):
            continue
        with gzip.open(source,'rt',newline='') as f:
            for row in csv.DictReader(f):
                key=tuple(row[k] for k in ('scenario','arm','variant','policy'))
                seed=int(row['seed'])
                assert seed not in groups[key],(key,seed)
                groups[key][seed]=row
    return groups


def paired_checks(groups):
    checks=0
    for (boss,arm,variant,policy), rows in sorted(groups.items()):
        if variant!='redesign':
            continue
        target=BOSSES[boss][1] if boss in BOSSES else 'control'
        expected=set(OLD_SEEDS[:30 if boss in BOSSES else 5])
        assert set(rows)==expected
        ref=groups[boss,arm,target,policy]
        for seed,row in rows.items():
            assert all(ref[seed][key]==row[key] for key in row if key not in ('variant','runner_ms')), (
                boss,arm,seed,[key for key in row if key not in ('variant','runner_ms') and ref[seed][key]!=row[key]])
            checks+=1
    assert checks==330,checks
    return checks


def count_events(actual):
    counts=Counter()
    for row in actual:
        counts['wind']+=int(row['orba_wind'])
        counts['sequence']+=int(row['orba_sequence'])
        counts['avoids']+=int(row['zephyra_avoids'])
        counts['seals']+=int(row['zephyra_seals'])
        trace=json.loads(row['trace'])
        changes={}
        for turn in trace:
            after=turn.get('after')
            if not after or turn['wave']!=4:
                continue
            if after['thirdPhase']!=turn['thirdPhase'] and turn['barrierAt']>0:
                counts['phase_replaces']+=1
            if after['expiry'] and after['expiry']!=changes.get('expiry'):
                counts['natural_expiries']+=1
                changes['expiry']=after['expiry']
            if turn['gap']==turn['turn'] and after['barrierAt']==turn['turn']+1 and after['thirdPhase']==turn['thirdPhase']:
                counts['reopens']+=1
        reserve=[event[2] for event in json.loads(row['events']) if event[1]=='reserve']
        counts['reserves']+=len(reserve)
        for cost in reserve:
            counts['reserve_with_attack']+=bool(cost['attacks'])
            counts['omitted_attack_actions']+=len(cost['attacks'])
            counts['reserve_full_heal']+=bool(cost['healPairs']) and cost['lostHeal']==0 and not cost['attacks']
            counts['effective_unrealized_heal']+=cost['lostHeal']
            counts['reserves_effect_proxy']+=bool(cost['attacks'] and cost['enemyHpAfter']>0) or cost['lostHeal']>0
    return counts


def main(root):
    g=load(root)
    print('Same seeded inputs, recorded state and rewards on exclusion/leakage pairs:',paired_checks(g))
    primary={k for k in g if k[0] in BOSSES and k[2]!='redesign'}
    expected={(boss,arm,variant,policy) for boss in BOSSES for arm in STAGES[boss][2]
              for variant,policy in product(('control',*BOSSES[boss]),POLICIES)}
    assert primary==expected and len(primary)==90
    seeds=set(sum(COHORTS.values(),[]))
    assert len(seeds)==230 and all(set(g[k])==seeds for k in primary)
    events=('wind','sequence','natural_expiries','phase_replaces','reopens','avoids','seals',
            'reserves','reserve_with_attack','omitted_attack_actions','reserve_full_heal',
            'effective_unrealized_heal','reserves_effect_proxy')
    fields=('boss','party','variant','policy','cohort','n','wins','losses','expired','gain_vs_control','lose_vs_control',
            'gain_vs_52','lose_vs_52','win_median','win_p90','win_over20','win_over30',
            'loss_median','loss_p90','loss_over20','loss_over30','win_hp_pct_median',
            'heal_median','mitigation_median','per_stamina_win','paired_trace_rng_different',*events)
    with (root/'summary.csv').open('w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(fields)
        for key in sorted(primary):
            boss,arm,variant,policy=key
            for cohort, cohort_seeds in COHORTS.items():
                rows=[g[key][seed] for seed in cohort_seeds]
                won=[r for r in rows if r['outcome']=='win']
                lost=[r for r in rows if r['outcome']=='loss']
                baseline=[g[boss,arm,'control',policy][seed] for seed in cohort_seeds]
                old=[g[boss,arm,BOSSES[boss][0],policy][seed] for seed in cohort_seeds]
                against_control=Counter((a['outcome'],b['outcome']) for a,b in zip(baseline,rows))
                against_old=Counter((a['outcome'],b['outcome']) for a,b in zip(old,rows))
                count=count_events(rows)
                writer.writerow((*key,cohort,len(rows),len(won),len(lost),sum(r['expired']=='True' for r in rows),
                    against_control['loss','win'],against_control['win','loss'],against_old['loss','win'],against_old['win','loss'],
                    *distribution([int(r['consumed_turns']) for r in won]),
                    *distribution([int(r['consumed_turns']) for r in lost]),
                    round(median(100*int(r['end_hp'])/int(r['start_hp']) for r in won),2) if won else '',
                    median(int(r['heal']) for r in rows),median(int(r['partial_hit_mitigation']) for r in rows),
                    round(len(won)/sum(int(r['cost']) for r in rows),6),
                    sum(a['random_draws']!=b['random_draws'] for a,b in zip(old,rows)),
                    *(count[e] for e in events)))
    print('Registered primary cases:',len(primary)*len(seeds))


if __name__=='__main__':
    main(Path(sys.argv[1]))
