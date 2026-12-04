"""Build the registered matrix summary and separate negative controls."""
from collections import defaultdict
import argparse
import csv
import json
from math import ceil
from pathlib import Path
from statistics import median
from itertools import product
import gzip

ENGINES=('chromium','wpe','gtk')
VERSIONS=('39','47','52')
CONDITIONS=('cold','controlled','delayed')
WIDTHS=(320,390,768)
SCENES=('normal','orba','zephyra')
NEGATIVE={'broken':'decode-error','deadline':'decode-timeout','blank':'pixel-failure'}


def read(path):
    if path.suffix=='.gz':
        with gzip.open(path,'rt',encoding='utf-8') as file:
            return [json.loads(line) for line in file]
    return [json.loads(line) for line in path.read_text().splitlines()]


def percentile(values,p):
    s=sorted(values)
    return s[ceil(p*len(s))-1] if s else None


def describe(values):
    return (min(values),median(values),percentile(values,.9),max(values)) if values else ('',)*4


def main():
    p=argparse.ArgumentParser()
    p.add_argument('runs',type=Path)
    p.add_argument('out',type=Path)
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    groups=defaultdict(list)
    keys=set()
    negative=[]
    fields=('engine','version','condition','width','scene','repeat','status','asset_status','operation',
            'decode_ms','accept_ms','first_weak','initial_enemy','initial_hand','initial_ally',
            'final_enemy','final_hand','final_ally','controller_at_start','non_200_images','request_failures')
    with (args.out/'cases.csv').open('w',newline='') as output:
        writer=csv.DictWriter(output,fields,lineterminator='\n',extrasaction='ignore')
        writer.writeheader()
        for path in sorted(args.runs.glob('*/cases.jsonl'))+sorted(args.runs.glob('*.jsonl.gz')):
            for row in read(path):
                group=tuple(row[key] for key in ('engine','version','condition'))
                key=(*group,row['width'],row['scene'],row['repeat'])
                assert key not in keys,key
                keys.add(key)
                for when,keyname in (('initial','initial_pixels'),('final','pixels')):
                    for kind in ('enemy','hand','ally'):
                        row[f'{when}_{kind}']=row.get(keyname,{}).get(kind,{}).get('fraction')
                initial_values=[row[f'initial_{kind}'] for kind in ('enemy','hand','ally')]
                row['first_weak']=any(value is not None and value<.05 for value in initial_values)
                row['non_200_images']=sum(v[1]!=200 for v in row['network'])
                row['request_failures']=len(row['errors'])
                writer.writerow(row)
                if row['condition'] in NEGATIVE:
                    negative.append(row)
                else:
                    groups[group].append(row)
    expected=set(product(ENGINES,VERSIONS,CONDITIONS,WIDTHS,SCENES,range(1,4)))
    expected.update(product(ENGINES,('52',),NEGATIVE,(390,),('normal',),(1,)))
    assert keys==expected, (len(keys),len(expected),sorted(expected-keys)[:20])
    assert sorted((x['engine'],x['condition'],x['status']) for x in negative)==sorted(
        (engine,case,status) for engine in ENGINES for case,status in NEGATIVE.items())
    assert all(row['operation']=='not-run' for row in negative)
    assert all(row['non_200_images']>=1 for row in negative if row['condition']=='broken')
    header=('engine','version','condition','cases','passed','asset_rejected','click_failed','other_error','initial_weak',
            'decode_min','decode_median','decode_p90','decode_max','accept_min','accept_median','accept_p90','accept_max')
    with (args.out/'timing.csv').open('w',newline='') as output:
        writer=csv.writer(output,lineterminator='\n')
        writer.writerow(header)
        for key,rows in sorted(groups.items()):
            passed=sum(r['status']=='pass' for r in rows)
            assets=sum(r['asset_status'] not in ('ready','not-run') for r in rows)
            clicks=sum(r['operation'] in ('click-timeout','no-advance') for r in rows)
            other=len(rows)-passed-assets-clicks
            writer.writerow((*key,len(rows),passed,assets,clicks,other,sum(r['first_weak'] for r in rows),
                             *describe([r['decode_ms'] for r in rows if 'decode_ms' in r]),
                             *describe([r['accept_ms'] for r in rows if r['asset_status']=='ready'])))
    for engine in ENGINES:
        subset=[r for k,v in groups.items() if k[0]==engine for r in v]
        print(engine,len(subset),'pass',sum(r['status']=='pass' for r in subset),
              'first weak',sum(r['first_weak'] for r in subset),
              'asset ready',sum(r['asset_status']=='ready' for r in subset),
              'rejected clicks',sum(r['operation']=='click-timeout' for r in subset))
    print(len(negative),'negative controls refused with expected outcome')


if __name__=='__main__':
    main()
