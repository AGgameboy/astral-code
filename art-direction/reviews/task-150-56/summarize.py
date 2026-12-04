"""Recount historical logs and the preregistered actionability cases."""
from collections import Counter
import csv
import gzip
from itertools import product
import json
from pathlib import Path
import sys


def save_csv(path, rows):
    with path.open('w',newline='') as f:
        writer=csv.DictWriter(f,rows[0].keys(),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def old_wpe(source, output):
    rows=[]
    for path in sorted(source.glob('wpe-[0-9][0-9].jsonl.gz')):
        with gzip.open(path,'rt',encoding='utf-8') as f:
            for line in f:
                record=json.loads(line)
                rows.append(dict(**{k:record[k] for k in ('version','width','scene','condition','repeat','status','asset_status','operation')},
                    decode_ms=record['decode_ms'],accept_ms=record['accept_ms'],
                    connected_sw=bool(record.get('controller_at_start')),
                    ready_image_count=sum(len(images) for images in record['ready_state']['images'].values()),
                    actionability_stable_wait='visible, enabled and stable' in record.get('click_error',''),
                    pre_input_button='unmeasured',post_input_dom='unmeasured',trusted_events='unmeasured',
                    raf='unmeasured',cpu_load='unmeasured'))
    assert len(rows)==243
    assert len({(r['version'],r['width'],r['scene'],r['condition'],r['repeat']) for r in rows})==243
    failed=[r for r in rows if r['status']=='click-timeout']
    assert len(failed)==54 and all(r['actionability_stable_wait'] and r['asset_status']=='ready' for r in failed)
    save_csv(output/'historical-55.csv',rows)
    breakdown=[]
    for key in ('version','width','scene','condition'):
        for value in sorted({r[key] for r in rows}):
            selected=[r for r in rows if r[key]==value]
            breakdown.append(dict(field=key,value=value,n=len(selected),timeout=sum(r['status']=='click-timeout' for r in selected)))
    save_csv(output/'historical-55-counts.csv',breakdown)


def earlier(older49, older52, older54, output):
    shots=[]
    for task,root in (('49',older49),('52',older52)):
        for path in sorted(root.glob('*/*geometry.json')):
            data=json.loads(path.read_text())
            shots.append(dict(task=task,case=path.parent.name,file=path.name,
                              raf_after_failure=data['frames'],distinct_rectangles=len({tuple(s['box']) for s in data['wallSamples']})))
    save_csv(output/'historical-flow.csv',shots)
    with (older54/'wpe.jsonl').open() as f:
        cases=[json.loads(l) for l in f]
    assert len(cases)==36
    print('54 WPE',Counter(c['click'] for c in cases),'post-shot frame increments',
          Counter(c['decoded_frame']['frame']-c['first_frame']['frame'] for c in cases))
    print('49/52 snapshots',Counter((r['task'],r['raf_after_failure'],r['distinct_rectangles']) for r in shots))


def newer(runs,output):
    rows=[]
    for path in sorted(runs.glob('*/results.jsonl')):
        for line in path.read_text().splitlines():
            r=json.loads(line)
            before,after=r['before'],r['after']
            rows.append(dict(**{k:r[k] for k in ('engine','browser','condition','action','repeat','outcome','click_ms')},
                 frame_before=len(before['frames']),frame_during=len(after['frames'])-len(before['frames']),
                 warmup_ms=round(before['at'],1),turn_before=before['turn'],turn_after=after['turn'],
                 rect_same=before['button']['rect']==after['button']['rect'] if after['button'] else False,
                 enabled_before=not before['button']['disabled'],
                 center_hit=before['button']['centerHits'],
                 trusted_clicks=sum(e['type']=='click' and e['trusted'] and e['target']=='パス'
                                    for e in after['events'][len(before['events']):]),
                 load1_before=(r['load_before']['/proc/loadavg'] or '').split(' ')[0],
                 load1_after=(r['load_after']['/proc/loadavg'] or '').split(' ')[0],
                 error=r.get('error','')))
    expected=set(product(('wpe','gtk','chromium'),('cold','delayed'),('none','shot','reference'),(1,2,3)))
    assert len(rows)==54
    assert {(r['engine'],r['condition'],r['action'],r['repeat']) for r in rows}==expected
    save_csv(output/'cases.csv',rows)
    print('56',Counter((r['engine'],r['condition'],r['action'],r['outcome']) for r in rows))
    print('56 click reach',Counter((r['engine'],r['outcome'],bool(r['trusted_clicks'])) for r in rows))
    print('56 frame categories',Counter((r['engine'],r['outcome'],bool(r['frame_during'])) for r in rows))

if __name__=='__main__':
    old55,old49,old52,old54,runs,out=(Path(p) for p in sys.argv[1:])
    old_wpe(old55,out)
    earlier(old49,old52,old54,out)
    newer(runs,out)
