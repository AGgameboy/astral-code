"""Pre-register fixed compositions, policy names, controls, and allowed scopes."""
import hashlib
import json
from pathlib import Path

from runner81 import PARTIES, ARMS

STATS={'orba':{'hit':[1386,1512,1638],'burst':[2145,2340,2535],'hp':[35879,37587,39296]},
       'zephyra':{'hit':[1323,1386],'burst':[2048,2145],'hp':[32361,33902]}}
POLICIES={'orba':('wind','nonwind','blind'),'zephyra':('blind','avoid','stance','receive')}
PRIMARY={'orba':{'a':'wind','b':'nonwind'},'zephyra':{'a':'stance','b':'receive'}}
CONTROLS={'orba':('base','booking','coincidence','hp70'),
          'zephyra':('base','fixed74')}
REGRESSION={'normal1':'initial','normal30':'guard','medium':'guard','gather2':'guard',
            'gather3':'guard','outside':'guard','orbaLower':'guard','zephyraLower':'guard'}
CODE=('site/trial-137/index.html','site/trial-137/sw.js','runner81.py','build81.py',
      'plan81.py','aggregate81.py','fixed78/trial-137/index.html')


def raid(boss, side, policy, control, lineup=None):
    scenario=boss+'6'
    stat=control if control.startswith(boss+'-') else ''
    exp=''
    arm74=''
    arm78=''
    if boss=='orba':
        exp='orba-100-0-120' if control=='hp70' else ''
        arm74='orba-pressure' if control=='coincidence' else ''
        arm78='orba-book' if control in ('booking','historical') else ''
    else:
        exp='zephyra-120-1-100'
        arm74='' if control=='affinity' else 'zephyra-fire'
        arm78='' if control=='fixed74' else 'zephyra-power'
    return [scenario, lineup or f'{scenario}-{side}', policy, f'{boss}-next', exp, arm74, arm78, stat]


def build(chosen=None):
    phases={x:{} for x in ('tune','replay','evaluate','replace','regress')}
    for boss in POLICIES:
        stats=[f'{boss}-{stat}-{amount}' for stat, amounts in STATS[boss].items() for amount in amounts]
        for side in 'ab':
            p=PRIMARY[boss][side]
            phases['replay'][f'{boss}-{side}']=raid(boss,side,side,'historical')
            tune_policies=(p,'blind') if boss=='zephyra' else (p,)
            for arm in [*CONTROLS[boss],*stats]:
                for policy in tune_policies:
                    phases['tune'][f'{boss}-{side}-{policy}-{arm}']=raid(boss,side,f'stat-{policy}-{side}',arm)
            if chosen is None:
                continue
            arm=chosen[boss]
            for policy in POLICIES[boss]:
                for label, candidate in [('candidate',arm),('base','base')]:
                    phases['evaluate'][f'{boss}-{side}-{policy}-{label}']=raid(boss,side,f'stat-{policy}-{side}',candidate)
                phases['replace'][f'{boss}-{side}-{policy}']=raid(boss,side,f'stat-{policy}-{side}',arm)
            lineup=PARTIES[boss+'6'][side]
            for unit in lineup:
                replacement=f'{boss}6-{side}-drop{unit}'
                assert replacement in ARMS
                phases['replace'][f'{boss}-{side}-drop{unit}']=raid(boss,side,f'stat-{p}-{side}',arm,replacement)
            if boss=='zephyra':
                for label, policy, candidate in [('asoff','asoff',arm),('color','color',arm),('affinity',p,'affinity')]:
                    job=raid(boss,side,f'stat-{policy}-{side}',candidate)
                    if label=='affinity':
                        job[-1]=arm
                        # The HTML permits the registered diagnostic affinity toggle only with its explicit flag.
                    phases['replace'][f'{boss}-{side}-{label}']=job
    if chosen:
        for side in 'cd':
            for phase in ('evaluate','replace'):
                phases[phase][f'zephyra-{side}-flame-free']=raid('zephyra',side,side,chosen['zephyra'])
        for route, lineup in REGRESSION.items():
            boss='zephyra' if route=='zephyraLower' else 'orba'
            config=raid(boss,'a','counter',chosen[boss])
            config[:2]=[route,lineup]
            phases['regress'][f'{route}-candidate']=config
            phases['regress'][f'{route}-fixed']=config
    return {'policies':POLICIES,'primary':PRIMARY,'parties':PARTIES,'approved':STATS,
            'controls':CONTROLS,'regression':REGRESSION,**phases,'selection':chosen,
            'sha256':{file:hashlib.sha256(Path(file).read_bytes()).hexdigest() for file in CODE}}


if __name__=='__main__':
    print(json.dumps(build(),indent=2))
