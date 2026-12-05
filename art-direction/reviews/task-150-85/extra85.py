"""Use any remaining shared budget on one diagnostic Orba comparison."""
import json
import multiprocessing as mp
from pathlib import Path
from explore85 import CAP, CELLS, count, run_point


def main():
    path = Path('data/orba-decision.json')
    orba = json.loads(path.read_text())
    zephyra = json.loads(Path('data/zephyra-decision.json').read_text())
    assert orba['total'] == count('orba') and zephyra['total'] == count('zephyra')
    boundaries = len(Path('logs/boundary-attempts.log').read_text().splitlines())
    label = (250, 175, 150)
    needed = 20 * len(CELLS['orba'])
    if (orba['candidate'] is not None or not orba['observed_zero']
            or list(label) in orba['points'] or orba['total'] + zephyra['total'] + boundaries + needed > 4000):
        return
    CAP['orba'] = orba['total'] + needed
    with mp.get_context('spawn').Pool(2) as pool:
        point = run_point('orba', label, pool)
    orba['total'] = count('orba')
    orba['points'].append(list(label))
    if point['eligible_screen']:
        orba['candidate'] = point
    path.write_text(json.dumps(orba, indent=2)+'\n')


if __name__ == '__main__':
    main()
