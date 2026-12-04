"""Project TASK-150-44 growth candidates from the pinned TASK-150-43 unit audit."""
import argparse
import csv
from pathlib import Path

EVOLVING = {3, 7, 11, 15, 19, 23}
MODELS = ('current', 'fixed', 'proportional', 'role', 'recommended')
ROLE_RATES = {'攻撃': (4, 14), '防御': (6, 11), '回復': (5, 10), '支援': (5, 11), 'バランス': (5, 12)}
PARTIES = (
    ('初期4体', (0, 4, 8, 12), 'standard', (1, 25, 50)),
    ('初期★3の5体', (0, 4, 8, 12, 16), 'standard', (1, 25, 50)),
    ('オル先頭の★3–4', (13, 4, 8, 12, 0), 'standard', (1, 25, 50)),
    ('進化5体', (15, 3, 7, 11, 19), 'evolved', (50, 51, 70)),
)
# Unmitigated strike and target HP from the pinned fixed code and TASK-150-41/42 evidence.
ENEMIES = (
    ('通常 STAGE 1', 470, 132),
    ('採取中級・最終波', 3150, 350),
    ('採取上級・最終波', 6800, 570),
    ('オルバ上級・ボス通常打撃', 3672, 355),
    ('オルバ絶級・ボス通常打撃', 34170, 1260),
    ('オルバ絶級・ボス強撃', 34170, 1950),
    ('ゼフィラ絶級・ボス通常打撃', 30820, 1260),
    ('ゼフィラ絶級・ボス強撃', 30820, 1950),
)


def role(unit):
    active = set(unit['役割_固有技'].split('／'))
    passive = set(unit['役割_パッシブ'].split('／'))
    if '回復' in active:
        return '回復'
    if '防御' in active or '防御' in passive:
        return '防御'
    if active & {'パネル操作', '支援', '妨害'}:
        return '支援'
    if active == {'火力'} and passive == {'火力'}:
        return '攻撃'
    return 'バランス'


def stats(unit, form, level, model):
    hp, attack = int(unit['基礎HP']), int(unit['基礎攻撃'])
    if form == 'base':
        hp, attack = hp * 95 // 100, attack * 95 // 100
    n = min(level, 50) - 1
    extra = max(level - 50, 0)
    assert 1 <= level <= (70 if form == 'evolved' else 50)
    gain_hp, gain_attack = {
        'current': (0, 12*n),
        'fixed': (3*n//2, 12*n),
        'proportional': (hp*n//240, attack*12*n//140),
        'role': (hp*n*ROLE_RATES[role(unit)][0]//1200, ROLE_RATES[role(unit)][1]*n),
        'recommended': (hp*n//240, 12*n),
    }[model]
    return hp+gain_hp+2*extra, attack+gain_attack+12*extra


def hp_with_leader(hp, leader, unit):
    kind, value, *condition = leader['リーダー効果'].split()
    applies = not condition or condition[0].split(':', 1)[1] == unit['属性_実装']
    return hp * (100+int(value.rstrip('%'))) // 100 if kind == 'hp' and applies else hp


def write_csv(path, rows):
    with path.open('w', encoding='utf-8-sig', newline='') as file:
        writer = csv.DictWriter(file, rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('roster', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    with args.roster.open(encoding='utf-8-sig', newline='') as file:
        roster = {int(row['ID']): row for row in csv.DictReader(file)}
    assert set(roster) == set(range(60))
    units, parties, enemies = [], [], []
    for id, unit in roster.items():
        assert unit['進化'].startswith('進化前') == (id in EVOLVING)
        forms = (('base', (1,25,50)), ('evolved', (1,25,50,51,70))) if id in EVOLVING else (('standard',(1,25,50)),)
        for form, levels in forms:
            for level in levels:
                row = dict(id=id,name=unit['名称_実装'],rarity=unit['レア_実装'],role=role(unit),form=form,level=level,
                           route='既存所持の互換形態のみ' if form=='evolved' and level<50 else '通常育成到達')
                for model in MODELS:
                    row[model+'_hp'],row[model+'_attack'] = stats(unit,form,level,model)
                units.append(row)
            for level in range(2, 71 if form=='evolved' else 51):
                old, new = (stats(unit,form,n,'recommended') for n in (level-1,level))
                assert new[0]>old[0] and new[1]-old[1]==12
                assert new[1]==stats(unit,form,level,'current')[1]
        if id in EVOLVING:
            for model in MODELS:
                assert all(y>x for x,y in zip(stats(unit,'base',50,model),stats(unit,'evolved',50,model)))
    assert len(units)==210
    for label, ids, form, levels in PARTIES:
        for level in levels:
            row = dict(party=label,ids='/'.join(map(str,ids)),leader=ids[0],level=level)
            for model in MODELS:
                all_stats = [stats(roster[i],form,level,model) for i in ids]
                row[model+'_hp'] = sum(hp_with_leader(pair[0],roster[ids[0]],roster[i]) for i,pair in zip(ids,all_stats))
                row[model+'_attack_sum_raw'] = sum(pair[1] for pair in all_stats)
            row['recommended_fixed_heal350_pct'] = round(35000/row['recommended_hp'],2)
            parties.append(row)
            for scenario, target_hp, hit in ENEMIES:
                old, new = row['current_hp'], row['recommended_hp']
                enemies.append(dict(party=label,level=level,scenario=scenario,target_hp=target_hp,raw_hit=hit,
                                    current_hp=old,recommended_hp=new,current_remaining=old-hit,recommended_remaining=new-hit,
                                    current_full_hp_hits_to_defeat=(old+hit-1)//hit,
                                    recommended_full_hp_hits_to_defeat=(new+hit-1)//hit))
    assert next(p for p in parties if p['party']=='進化5体' and p['level']==50)['current_hp']==2832
    assert next(p for p in parties if p['party']=='進化5体' and p['level']==70)['current_hp']==3038
    for name, rows in [('units.csv',units),('parties.csv',parties),('enemy-thresholds.csv',enemies)]:
        write_csv(args.output/name, rows)
    print(f'Verified {len(roster)} units, {len(units)} form-level rows, {len(parties)} party rows, {len(enemies)} strike thresholds.')


if __name__ == '__main__':
    main()
