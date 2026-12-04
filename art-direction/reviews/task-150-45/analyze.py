"""Recompute historical turn counts and screen proposed kits against the existing roster."""
import argparse
from collections import Counter, defaultdict
import csv
from math import ceil
from pathlib import Path
import re
from statistics import median
from zipfile import ZipFile

TRIALS = {
    'task-150-41': ('raid', 'gather'),
    'task-150-42': ('orba6', 'orba3', 'zephyra6', 'gather3', 'gather2'),
}
PROFILES = {
    '護衛': ((280,75),(365,115),(470,150)),
    '回復': ((280,75),(365,115),(470,150)),
    '火力': ((250,84),(335,130),(425,165)),
}
UTILITY = ((265,79),(350,120),(450,155))
ROLE = {'護衛':'防御'}


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def write(path, rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def turns(reviews, out):
    groups=defaultdict(list)
    totals=Counter()
    for task,sources in TRIALS.items():
        for source in sources:
            for r in read(reviews/task/f'{source}.csv'):
                key=(task,source,r['mode'],int(r['stage']))
                assert r['outcome'] in ('win','loss','cap')
                for arm in (r['arm'],'ALL'):
                    for outcome in (r['outcome'],'ALL'):
                        groups[(*key,arm,outcome)].append(int(r['turns']))
                totals[task]+=1
    assert totals=={'task-150-41':420,'task-150-42':450}
    rows=[]
    for (task,source,mode,stage,arm,outcome), values in sorted(groups.items()):
        v=sorted(values)
        n=len(v)
        over20=sum(t>20 for t in v)
        over30=sum(t>30 for t in v)
        rows.append(dict(task=task,source=source,mode=mode,stage=stage,arm=arm,outcome=outcome,n=n,
                         minimum=v[0],median=median(v),p90=v[ceil(.9*n)-1],maximum=v[-1],
                         up_to20=n-over20,from21_to30=over20-over30,over20=over20,over30=over30,
                         over20_pct=round(100*over20/n,3),over30_pct=round(100*over30/n,3),
                         histogram=' '.join(f'{t}:{c}' for t,c in Counter(v).items())))
    write(out/'turn-distribution.csv',rows)
    print(f'Turn distribution verified: {sum(totals.values())} source rows, {len(rows)} summaries.')


def screen(reviews, fixed, out):
    with ZipFile(fixed) as z:
        html=z.read('trial-137/index.html').decode()
    skills={key:(int(cd),effect) for key,cd,effect in re.findall(r"^  (\w+): \{recast:(\d+), text:'([^']+)'",html,re.M)}
    roster=read(reviews/'task-150-43/roster.csv')
    assert {int(r['ID']) for r in roster}==set(range(60))
    candidates=(reviews/'task-150-43/CANDIDATES.md').read_text()
    rows=[]
    for line in candidates.splitlines():
        if not re.match(r'^\| N\d{2} ',line):
            continue
        key,faction,name,traits,kit,access,_=[p.strip() for p in line.strip('|').split('|')]
        element,species,rarity=traits.split('／')
        profile=kit.split('・',1)[0]
        skill=re.search(r'`(\w+)`',kit)[1]
        cooldown,effect=skills[skill]
        hp,atk=PROFILES.get(profile,UTILITY)[int(rarity)-3]
        peers=[u for u in roster if u['レア_実装']==rarity]
        exact=[u for u in peers if u['固有技効果']==effect and int(u['再使用ターン'])==cooldown]
        domain=[u for u in peers if ROLE.get(profile,profile) in u['役割_全体'].split('／')]
        same=[u for u in exact if u['属性_実装']==element]
        raw_screen=[u for u in same if hp>=int(u['基礎HP']) and atk>=int(u['基礎攻撃'])]
        ids=lambda group:'/'.join(u['ID'] for u in group)
        rows.append(dict(candidate=key,name=name,element=element,species=species,rarity=rarity,role=profile,
                         proposed_hp=hp,proposed_attack=atk,kit_pattern=skill,recast=cooldown,access=access,
                         role_peer_ids=ids(domain),same_kit_peer_ids=ids(exact),same_element_kit_ids=ids(same),
                         same_element_kit_not_lower_base_stats_ids=ids(raw_screen),
                         decision='保留・パッシブ／リーダー／条件が未確定'))
    assert [r['candidate'] for r in rows]==[f'N{i:02}' for i in range(1,31)]
    write(out/'candidate-screen.csv',rows)
    print('Screened 30 candidate rows against 60 existing units.')


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('reviews',type=Path)
    parser.add_argument('fixed_zip',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    turns(args.reviews,args.output)
    screen(args.reviews,args.fixed_zip,args.output)


if __name__=='__main__':
    main()
