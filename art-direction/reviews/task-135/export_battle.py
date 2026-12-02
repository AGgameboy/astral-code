"""Export measured wave diagnostics and assert prior outcomes still match."""
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
source = json.loads(Path(sys.argv[1]).read_text())
prior = json.loads((HERE.parent / 'task-134/raid-runs.json').read_text())
key = lambda run: (run['team'], run['level'], run['variation'], run['trial'])
index = {key(run): run for run in prior['runs']}
for run in source['followup']:
    assert run == index[key(run)]
waves = source['waveRows']
with (HERE / 'waves.csv').open('w', newline='') as file:
    writer = csv.DictWriter(file, fieldnames=list(waves[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(waves)
(HERE / 'battle.json').write_text(json.dumps(
    {'seed':source['seed'],'waves':waves,'rows':source['rows']}, ensure_ascii=False,indent=2)+'\n')
