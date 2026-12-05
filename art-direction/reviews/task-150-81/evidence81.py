"""Validate counterfactual scope and extract observable final-wave route evidence."""
import csv
import gzip
import json
from pathlib import Path


def read(path):
    with gzip.open(path, 'rt', newline='') as stream:
        return list(csv.DictReader(stream))


def scope(candidate, baseline):
    assert len(candidate)==len(baseline)==400
    for row, reference in zip(candidate,baseline):
        assert row['seed']==reference['seed']
        a,b=[json.loads(item['enemy_waves']) for item in (row, reference)]
        assert a[:-1]==b[:-1]
        stat,value=row['raid81'].split('-')[-2:]
        assert {key for key in a[-1] if a[-1][key]!=b[-1][key]}=={stat}
        assert a[-1][stat]==int(value)
        if row['outcome']==reference['outcome']=='win':
            assert all(row[key]==reference[key] for key in ('cost','gold','ore','dust','gem'))


def routes(rows):
    wins=[row for row in rows if row['outcome']=='win']
    no_final_evade=0
    protected=0
    witness=None
    for row in wins:
        events=json.loads(row['raid81_events'])
        attempted=[event['hit'] for event in events if event['hit'] and event['hit']['attempted']]
        no_evade=not any(hit['outcome']=='evaded' for hit in attempted)
        avoidance_by_defense=[hit for hit in attempted if hit['outcome']=='hit'
                              and hit['raw']>=hit['hp']>hit['applied']]
        no_final_evade+=int(no_evade)
        protected+=bool(avoidance_by_defense)
        if witness is None and no_evade and avoidance_by_defense:
            witness={'seed':row['seed'],'turns':row['consumed_turns'],'party_end_hp':row['end_hp'],
                     'lethal_without_mitigation':avoidance_by_defense[0]}
    return dict(wins=len(wins), no_final_evade=no_final_evade, alive_with_mitigation=protected,
                representative=witness)


def archived():
    for path in sorted(Path('inputs/art-direction/reviews/task-150-78/data').glob('eval-zephyra6-*.csv.gz')):
        entries=[]
        for row in read(path):
            for turn in json.loads(row['trace']):
                if turn['wave']==4 and turn['seal']>=0 and 550<=turn['hp']<=1300 and turn['hand'].count(6)<2:
                    hits=[effect[2] for effect in turn['effects'] if effect[2]>0]
                    if hits:
                        entries.append(dict(source=path.name,seed=row['seed'],turn=turn['turn'],
                                   hp=turn['hp'],enemy_hp=turn['enemy'],hand=turn['hand'],
                                   seal=turn['seal'],warning=turn['shownWarning'],timer=turn['timer'],
                                   actual_skills=turn['skills'],actual_hits=hits))
        if entries:
            yield min(entries,key=lambda row:(row['timer'],row['warning'] is not None,abs(row['hp']-900)))


def main():
    output={}
    for path in sorted(Path('data').glob('evaluate-*.csv.gz')):
        if path.name.endswith('-candidate.csv.gz'):
            rows=read(path)
            scope(rows,read(path.with_name(path.name.replace('-candidate.','-base.'))))
        elif path.name.endswith('-flame-free.csv.gz'):
            rows=read(path)
        else:
            continue
        output[path.name]=routes(rows)
    Path('analysis-witnesses.json').write_text(json.dumps(dict(routes=output,archived=list(archived())),indent=2)+'\n')
    print(f'{len(output)} independent candidate and flame-free groups covered')


if __name__=='__main__':
    main()
