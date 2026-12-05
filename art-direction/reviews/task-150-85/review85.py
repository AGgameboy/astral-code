"""Review route evidence for capped points without imposing a win floor per party."""
import json
from pathlib import Path
from explore85 import CELLS, read


def witnesses(boss,rates):
    routes={}
    for side,policy in CELLS[boss]:
        for row in read(boss,rates,side,policy):
            if row['outcome']!='win':
                continue
            events=json.loads(row['raid81_events'])
            hits=[e['hit'] for e in events if e['hit']]
            if any(h['outcome']=='evaded' for h in hits):
                continue
            mitigation=[h for h in hits if h['outcome']=='hit' and h['raw']>=h['hp']>h['applied']
                        and (h['guard'] or h['weaken'])]
            if mitigation:
                routes.setdefault(row['seed'],dict(side=side,policy=policy,turns=int(row['consumed_turns']),
                    end_hp=int(row['end_hp']),hit=mitigation[0]))
    return routes


def main():
    for boss in CELLS:
        file=Path(f'data/{boss}-decision.json')
        decision=json.loads(file.read_text())
        acceptable=[]
        for rates in decision['points']:
            stem='-'.join([boss,*map(str,rates)])
            p=json.loads(Path(f'data/{stem}.json').read_text())
            if not 0<p['maximum_wins']<=6 or p['max_raw']>=3510 or any(c['deadline_heavy'] for c in p['cells']):
                continue
            routes=witnesses(boss,rates)
            if routes:
                acceptable.append((p,routes))
        selected=decision['candidate']
        if selected is None and acceptable:
            selected,routes=min(acceptable,key=lambda pair:(pair[0]['rates'][2],-len(pair[1]),-pair[0]['maximum_wins']))
            decision['candidate']=selected
            decision['route_review']='Capped nonzero point. Existing defense yielded survival on observed winning seeds; zero in some lineup-policy cells is not itself an exclusion.'
        elif selected:
            routes=witnesses(boss,selected['rates'])
        else:
            routes={}
        decision['defense_witnesses']=routes
        file.write_text(json.dumps(decision,indent=2)+'\n')


if __name__=='__main__':
    main()
