"""Run only the bounded follow-up needed to resolve the two approved questions."""
import json
import multiprocessing as mp
import sys
from pathlib import Path

from explore85 import CAP, CELLS, SEEDS, STAGE, count, run_point, summarize, values

FIRST={'orba':(245,175,150),'zephyra':(175,125,100)}
REFERENCE={'orba':(250,175,150),'zephyra':(160,125,100)}
BUDGET={'orba':480,'zephyra':640}
BOUNDARY_ALLOWANCE=80


def qualifies(point):
    boss=point['boss']
    hit,burst,_=point['values']
    return (0<point['maximum_wins']<=6 and point['max_raw']<3510
            and (boss!='orba' or hit<burst)
            and not any(cell['deadline_heavy'] for cell in point['cells'])
            and any(cell['wins_no_final_evade'] for cell in point['cells']))


def alternatives(boss,p):
    if boss=='orba':
        if p['maximum_wins']>6 and not any(c['deadline_heavy'] for c in p['cells']):
            return [(245,175,155),(245,175,160)]
        return [(240,175,150),(245,175,145)]
    if p['maximum_wins']>6:
        return [(185,125,100),(200,125,100)]
    if p['maximum_wins']==0:
        return [(170,125,100),(165,125,100)]
    return [(180,125,100),(170,125,100)]


def main(boss):
    assert set(STAGE)==set(FIRST)==set(REFERENCE)==set(BUDGET)
    assert sum(BUDGET.values())+BOUNDARY_ALLOWANCE==1200
    assert json.loads(Path('seeds.json').read_text())==SEEDS
    CAP[boss]=BUDGET[boss]
    compare=summarize(boss,REFERENCE[boss])
    points=[]
    with mp.get_context('spawn').Pool(2) as pool:
        def probe(rates):
            hit,burst,_=values(boss,rates)
            ceiling=max(hit,(burst*12+5)//10 if boss=='zephyra' else burst)
            assert ceiling<3510 and (boss!='orba' or hit<burst)
            point=run_point(boss,rates,pool)
            points.append(point)
            return point
        selected=None
        first=probe(FIRST[boss])
        if qualifies(first):
            selected=first
        else:
            for near in alternatives(boss,first):
                point=probe(near)
                if qualifies(point):
                    selected=point
                    break
    assert count(boss)==20*len(points)*len(CELLS[boss])
    result=dict(boss=boss,points=points,reference=compare,candidate=selected,count=count(boss))
    Path(f'data/{boss}-limited-decision.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    main(sys.argv[1])
