"""Freeze disjoint new seed groups and named evaluation jobs."""
import hashlib
import json
from pathlib import Path
from explore85 import CELLS

CANDIDATES={'orba':(250,175,150),'zephyra':(160,125,100)}
REFERENCE={'normal1':'initial','normal30':'guard','medium':'guard','gather2':'guard','gather3':'guard',
           'outside':'guard','orbaLower':'guard','zephyraLower':'guard'}


def build():
    groups={}
    jobs={}
    def seed(name,size):
        start=400000009+4000000*len(groups)
        groups[name]=[start+7927*i for i in range(size)]
    for boss,cells in CELLS.items():
        for side in 'ab':
            group=f'eval-{boss}-{side}'
            seed(group,400)
            for s,policy in cells:
                if s==side:
                    jobs[f'{group}-{policy}']=[boss,side,f'stat-{policy}-{side}',CANDIDATES[boss],group,f'{boss}6-{side}',f'{boss}6','site']
            group=f'diagnostic-{boss}-{side}'
            seed(group,100)
            policy='blind' if boss=='zephyra' else ('wind' if side=='a' else 'nonwind')
            for tag,rates in [('candidate',CANDIDATES[boss]),('baseline',(100,100,100))]:
                jobs[f'{group}-{tag}']=[boss,side,f'stat-{policy}-{side}',rates,group,f'{boss}6-{side}',f'{boss}6','site']
            if boss=='zephyra':
                jobs[f'{group}-no-as']=[boss,side,f'stat-asoffblind-{side}',CANDIDATES[boss],group,f'{boss}6-{side}',f'{boss}6','site']
                jobs[f'{group}-replacement']=[boss,side,f'stat-blind-{side}',CANDIDATES[boss],group,f'{boss}6-{side}-drop3',f'{boss}6','site']
    for side in 'cd':
        group=f'diagnostic-zephyra-{side}'
        seed(group,100)
        jobs[group]=['zephyra',side,side,CANDIDATES['zephyra'],group,f'zephyra6-{side}','zephyra6','site']
    for route,arm in REFERENCE.items():
        boss='zephyra' if route=='zephyraLower' else 'orba'
        group=f'regression-{route}'
        seed(group,12)
        for origin in ('site','fixed'):
            jobs[f'{group}-{origin}']=[boss,'','counter',CANDIDATES[boss],group,arm,route,origin]
    historical=set(json.loads(Path('historical-seeds.json').read_text()))
    all_new=[value for values in groups.values() for value in values]
    assert len(set(all_new))==len(all_new) and not historical.intersection(all_new)
    files=['site/trial-137/index.html','site/trial-137/sw.js','fixed/trial-137/index.html',
           'fixed/trial-137/sw.js','runner81.py','runner86.py','explore85.py','build85.py',
           'plan86.py','audit86.py']
    return dict(candidates=CANDIDATES, policies=CELLS, jobs=jobs, seeds=groups, sha256={
        file:hashlib.sha256(Path(file).read_bytes()).hexdigest() for file in files})


if __name__=='__main__':
    print(json.dumps(build(),indent=2))
