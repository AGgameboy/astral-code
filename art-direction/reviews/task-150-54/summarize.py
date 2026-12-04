"""Regenerate the case-level pixel and loading summary from diagnostic JSONL."""
from collections import Counter
import csv
import json
from pathlib import Path
import sys


def main(root):
    rows=[]
    for engine in ('chromium','wpe','gtk'):
        cases=[json.loads(line) for line in (root/engine/'cases.jsonl').read_text().splitlines()]
        assert len(cases)==36
        assert len({(r['site'],r['width'],r['scene'],r['cache_mode']) for r in cases})==36
        for case in cases:
            assert 'failure' not in case,case
            row={k:case[k] for k in ('engine','browser','site','width','scene','cache_mode','click')}
            for moment in ('initial','delayed'):
                for group in ('enemy','hand','ally'):
                    row[f'{moment}_{group}']=case[f'visible_{moment}'][group]['fraction']
            row['start_controlled']=bool(case['initial']['sw'])
            row['end_controlled']=bool(case['sw_state']['control'])
            row['any_image_via_sw']=any(entry[3] for entry in case['network'])
            row['initial_weak']=min(row[f'initial_{g}'] for g in ('enemy','hand','ally'))<.05
            row['delayed_weak']=min(row[f'delayed_{g}'] for g in ('enemy','hand','ally'))<.05
            row['raf_delta']=case['decoded_frame']['frame']-case['first_frame']['frame']
            row['decode_ok']=sum(r['result']=='ok' for r in case['decode'])
            row['decode_total']=len(case['decode'])
            row['non_200_image_responses']=sum(r[1]!=200 for r in case['network'])
            row['network_failures']=len(case['errors'])
            row['page_errors']=len(case['js_errors'])
            row['canvas_count']=len(case['decoded_frame']['canvas'])
            rows.append(row)

    with (root/'summary.csv').open('w',newline='') as file:
        writer=csv.DictWriter(file,rows[0].keys(),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    for key in ('engine','cache_mode'):
        print(key,Counter(r[key] for r in rows))
    for engine in ('chromium','wpe','gtk'):
        selected=[r for r in rows if r['engine']==engine]
        print(engine,'initial weak',
              Counter((r['cache_mode'],r['site']) for r in selected if r['initial_weak']),
              'delayed weak',sum(r['delayed_weak'] for r in selected),
              'decode',sum(r['decode_ok'] for r in selected),sum(r['decode_total'] for r in selected),
              'click',Counter(r['click'] for r in selected))
    print('Image response and network errors:',
          sum(r['non_200_image_responses']+r['network_failures'] for r in rows))
    print('Canvas present:',sum(r['canvas_count']>0 for r in rows))


if __name__=='__main__':
    main(Path(sys.argv[1]))
