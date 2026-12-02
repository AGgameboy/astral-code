"""Export the per-seed followup and checkpoint counts from the VM harness."""
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
source = json.loads(Path(sys.argv[1]).read_text())
prior = json.loads((HERE.parent / 'task-133/valgas.json').read_text())
groups = defaultdict(list)
for run in source['followup']:
    groups[run['team'], run['level'], run['variation']].append(run)

rows = []
for (team, level, variation), runs in groups.items():
    assert len({x['seed'] for x in runs}) == len(runs)
    for cap in (30, 60, 120):
        observed = [next((snap for snap in run['snapshots'] if snap['turns'] == cap), run)
                    for run in runs]
        assert all(x['turns'] <= cap for x in observed)
        outcomes = Counter(x['outcome'] for x in observed)
        if cap == 30:
            baseline = next((x for x in prior['rows'] if x['team'] == team and x['level'] == level
                             and x['stage'] == 6 and x['variation'] == variation), None)
            if baseline:
                assert [outcomes[k] for k in ('win','defeat','cutoff')] == [
                    baseline['wins'],baseline['defeats'],baseline['turnCaps']]
        row = dict(team=team, level=level, variation=variation, cap=cap,
                   wins=outcomes['win'], defeats=outcomes['defeat'], cutoffs=outcomes['cutoff'],
                   reached_final=sum(x['wave'] == 5 for x in observed),
                   mean_win_turns=round(mean(x['turns'] for x in observed if x['outcome']=='win'),2)
                   if outcomes['win'] else None)
        if cap == 120:
            row.update(mean_damage=round(mean(x['damage'] for x in runs),2),
                       mean_healing=round(mean(x['healing'] for x in runs),2),
                       mean_skills=round(mean(x['skills'] for x in runs),2))
        rows.append(row)
with (HERE/'raid-checkpoints.csv').open('w',newline='') as file:
    writer=csv.DictWriter(file,fieldnames=list(rows[-1]),lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
(HERE/'raid-runs.json').write_text(json.dumps(
    {'seed':source['seed'],'checkpoints':rows,'runs':source['followup']},
    ensure_ascii=False,separators=(',',':'))+'\n')
