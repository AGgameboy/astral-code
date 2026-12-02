"""Extract wave and per-seed results from the existing VM harness output."""
import csv
import json
import sys
from pathlib import Path

root=Path(__file__).resolve().parent
source=json.loads(Path(sys.argv[1]).read_text())
rows=source['rows']
assert len(rows)==12 and all(r['wins']+r['defeats']+r['turnCaps']==r['trials'] for r in rows)
assert all(r['redraws']<=r['placements']<=r['turns']*5 for r in rows)
for name,data in (('battle',rows),('waves',source['waveRows'])):
    with (root/f'{name}.csv').open('w',newline='') as file:
        writer=csv.DictWriter(file,fieldnames=list(data[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(data)
(root/'battle.json').write_text(json.dumps(
    {k:source[k] for k in ('seed','rows','waveRows','followup')},separators=(',',':'))+'\n')
