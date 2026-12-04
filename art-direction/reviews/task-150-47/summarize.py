"""Aggregate and validate paired runs from analyze.py."""
import csv
import json
import math
from pathlib import Path
import statistics
import sys

from analyze import MODES, SEEDS, STAGES


def median(values):
    return round(statistics.median(values), 4) if values else ''


def add_distribution(row, key, values):
    values = sorted(values)
    row[key + '_median'] = median(values)
    row[key + '_p90'] = values[math.ceil(.9 * len(values)) - 1] if values else ''
    for limit in (20, 30):
        count = sum(n > limit for n in values)
        row[f'{key}_over{limit}'] = count
        row[f'{key}_over{limit}_rate'] = round(count / len(values), 4) if values else ''


def main(directory):
    result = []
    for scenario, (_, _, arms) in STAGES.items():
        with (directory / (scenario + '.csv')).open(newline='') as stream:
            runs = list(csv.DictReader(stream))
        assert len(runs) == len(SEEDS) * len(MODES) * len(arms)
        for arm in arms:
            for variant in MODES:
                selected = [r for r in runs if r['arm'] == arm and r['variant'] == variant]
                assert [int(r['seed']) for r in selected] == SEEDS
                wins = sum(r['outcome'] == 'win' for r in selected)
                expires = sum(r['expired'] == 'True' for r in selected)
                assert all(r['outcome'] in ('win', 'loss') for r in selected)
                assert all(r['outcome'] == 'loss' and r['consumed_turns'] == '30'
                           for r in selected if r['expired'] == 'True')
                if variant in ('limit', 'both') and scenario in ('orba6', 'zephyra6'):
                    assert all(int(r['consumed_turns']) <= 30 for r in selected)
                else:
                    assert not expires
                for outcome in ('win', 'loss'):
                    group = [r for r in selected if r['outcome'] == outcome]
                    row = dict(scenario=scenario, arm=arm, variant=variant,
                               outcome=outcome, samples=len(group), wins_total=wins,
                               win_rate=round(wins / len(selected), 4), expired_total=expires,
                               expired_rate=round(expires / len(selected), 4),
                               wins_per_stamina=round(wins / sum(int(r['cost']) for r in selected), 4))
                    for key in ('turns', 'consumed_turns'):
                        add_distribution(row, key, [int(r[key]) for r in group])
                    for key in ('heal', 'partial_hit_mitigation', 'no_attack_turns', 'skills_used', 'end_hp',
                                'damage_taken', 'enemy_hits', 'burst_hits', 'final_wave_start_hp'):
                        row[key + '_median'] = median([int(r[key]) for r in group if r[key] != ''])
                    row['final_wave_start_hp_fraction_median'] = median([
                        int(r['final_wave_start_hp']) / int(r['start_hp']) for r in group if r['final_wave_start_hp']])
                    row['final_wave_end_hp_fraction_median'] = median([
                        max(0, int(r['end_hp'])) / int(r['start_hp']) for r in group if r['final_wave_start_hp']])
                    row['heal_per_max_hp_median'] = median([
                        int(r['heal']) / int(r['start_hp']) for r in group])
                    first_wave_hits = [json.loads(r['wave_observations'])[0]['player_turns_before_hit']
                                       for r in group]
                    row['first_wave_turn_to_first_hit_median'] = median([
                        turn for turn in first_wave_hits if turn is not None])
                    for key in ('gold', 'ore', 'dust', 'gem', 'damage', 'heal'):
                        row[key + '_per_stamina'] = round(sum(int(r[key]) for r in group) /
                                                        sum(int(r['cost']) for r in group), 4) if group else ''
                    result.append(row)
    with (directory / 'summary.csv').open('w', newline='') as stream:
        writer = csv.DictWriter(stream, result[0].keys(), lineterminator='\n')
        writer.writeheader()
        writer.writerows(result)
    for row in result:
        if row['outcome'] == 'win' and row['variant'] in ('control', 'both'):
            print(*(row[key] for key in ('scenario', 'arm', 'variant', 'wins_total', 'expired_total',
                  'consumed_turns_median', 'consumed_turns_p90', 'final_wave_end_hp_fraction_median')))


if __name__ == '__main__':
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd())
