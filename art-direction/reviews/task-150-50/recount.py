"""Recount TASK-150-47 data without running the game."""
from collections import defaultdict
import csv
from math import ceil, sqrt
from pathlib import Path
from statistics import median
import sys

SCENARIOS = ('normal1', 'normal30', 'gather2', 'gather3', 'outside', 'orba6', 'zephyra6')


def wilson(successes, count):
    z = 1.959964
    p = successes / count
    d = 1 + z*z/count
    center = (p + z*z/(2*count)) / d
    half = z*sqrt(p*(1-p)/count + z*z/(4*count*count)) / d
    return round(100*max(0, center-half), 1), round(100*min(1, center+half), 1)


def summarize(source, destination):
    groups = defaultdict(dict)
    for scenario in SCENARIOS:
        with (source / f'{scenario}.csv').open(newline='') as handle:
            for row in csv.DictReader(handle):
                assert row['scenario'] == scenario
                key = scenario, row['arm'], row['variant']
                seed = int(row['seed'])
                assert seed not in groups[key]
                assert row['outcome'] in ('win', 'loss')
                groups[key][seed] = row
    assert len(groups) == 56 and all(len(group) == 30 for group in groups.values())
    assert all(set(group) == set(next(iter(groups.values()))) for group in groups.values())

    fields = ('scenario', 'arm', 'variant', 'n', 'wins', 'losses', 'expiry_losses', 'wilson_low_pct',
              'wilson_high_pct', 'win_turn_median', 'win_turn_p90', 'win_hp_pct_median',
              'control_loss_to_win', 'control_win_to_loss')
    with destination.open('w', newline='') as handle:
        writer = csv.writer(handle, lineterminator='\n')
        writer.writerow(fields)
        for (scenario, arm, variant), group in groups.items():
            wins = [r for r in group.values() if r['outcome'] == 'win']
            turns = sorted(int(r['consumed_turns']) for r in wins)
            expired = [r for r in group.values() if r['expired'] == 'True']
            assert all(r['outcome'] == 'loss' and r['consumed_turns'] == '30' for r in expired)
            control = groups[scenario, arm, 'control']
            gained = sum(r['outcome'] == 'win' and control[seed]['outcome'] == 'loss'
                         for seed, r in group.items())
            lost = sum(r['outcome'] == 'loss' and control[seed]['outcome'] == 'win'
                       for seed, r in group.items())
            writer.writerow((scenario, arm, variant, len(group), len(wins), len(group)-len(wins),
                             len(expired), *wilson(len(wins), len(group)),
                             median(turns) if turns else '', turns[ceil(.9*len(turns))-1] if turns else '',
                             round(median(100*int(r['end_hp'])/int(r['start_hp']) for r in wins), 1) if wins else '',
                             gained, lost))


if __name__ == '__main__':
    summarize(Path(sys.argv[1]), Path(sys.argv[2]))
