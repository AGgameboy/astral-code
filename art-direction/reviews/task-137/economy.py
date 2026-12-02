"""Generate integrated trial projections from the published TASK-136 model."""
from pathlib import Path
import csv
import json
import runpy

here=Path(__file__).resolve().parent
model=runpy.run_path(str(here.parent/'task-136/models.py'))
rows=model['simulate_growth'](integrated=True)
assert len(rows)==15
with (here/'economy.csv').open('w',newline='') as out:
    writer=csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
(here/'economy.json').write_text(json.dumps(rows,indent=2)+'\n')
