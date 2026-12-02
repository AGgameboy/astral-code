"""Deterministic F2P scenario ledger with seeded evolution and summon draws."""
import csv
import json
import random
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
REVIEW = HERE.parent
DATA = json.loads((REVIEW / 'task-130/browser-results.json').read_text())
QUESTS = {(q['mode'], q['stage']): q
          for q in json.loads((REVIEW / 'task-131/quest-rewards.json').read_text())}
TIERS = DATA['rewardSamples']['gather']
SCENARIOS = {
    'low': (2, 60, 1000),
    'standard': (5, 75, 2000),
    'high': (10, 90, 3000),
}
CHECKPOINTS = (1, 7, 30, 90)


def summon_rarity(rng, misses):
    roll = rng.randrange(1000)
    if misses == 99 or roll == 0:
        return 6
    if roll < 121:
        return 5
    return 4 if roll < 471 else 3


def projection(name, attempts, win_percent, first_budget):
    rng = random.Random(134)
    drop_rng = random.Random(1340)
    normal, event, wins, losses, carry, pity, level = 1, 1, 0, 0, 0, 0, 1
    income, wallet, drops, misses, activities, ranks, spending = (Counter() for _ in range(7))
    wallet.update(gem=DATA['before']['gem'], gold=DATA['before']['gold'])
    milestone = None
    for day in range(1, 91):
        for step in range(attempts):
            # A cyclic route of three forward runs, one fire gather and one event.
            planned = ('normal', 'normal', 'normal', 'gather', 'event')[((day - 1)*attempts + step) % 5]
            mode = planned if normal >= 5 else 'normal'
            carry += win_percent
            if carry < 100:
                losses += 1
                continue
            carry -= 100
            wins += 1
            activities[mode] += 1
            if mode == 'gather':
                tier = [t for t in TIERS if normal >= t['unlock']][-1]
                changes = dict(gold=tier['gold'], fire=tier['ore'], dust=tier['dust'])
            else:
                frontier = normal if mode == 'normal' else event
                limit = 150 if mode == 'normal' else 60
                stage = min(frontier, limit)
                quest = QUESTS[mode, stage]
                reward = quest['first' if frontier <= limit else 'repeat']
                if mode == 'normal':
                    normal = min(normal + 1, 151)
                    piece, chance, guarantee = ('p36', 'p45', 'p48')[(stage-1)%3], .25, 5
                else:
                    event = min(event + 1, 61)
                    piece, chance, guarantee = 'p38', .35, 4
                changes = dict(gold=reward['gold'], gem=reward['gem'], dust=reward.get('dust', 0),
                               event_pt=reward.get('points', 0))
                changes['fire' if quest['element'] == 0 else 'other_ore'] = reward.get('ore', 0)
                for key, rate, cap in ((piece,chance,guarantee),('fire_seal',.4,4),('human_seal',.5,3)):
                    misses[key] += 1
                    if misses[key] >= cap or drop_rng.random() < rate:
                        drops[key] += 1
                        misses[key] = 0
            income.update(changes)
            wallet.update(changes)
        # A single fire starter consumes upgrade resources, other units are not trained in this ledger.
        while level < 50:
            next_level = level + 1
            ore, dust = (1,0) if next_level <= 20 else (2,1) if next_level <= 35 else (3,2)
            cost = dict(gold=200,fire=ore,dust=dust)
            if any(wallet[k] < value for k,value in cost.items()):
                break
            wallet.subtract(cost)
            spending.update(cost)
            level = next_level
            if level == 50:
                milestone = day
        # Initial pull budget, then up to half of earned gems across weekly sessions.
        if day == 1 or day % 7 == 0:
            budget = first_budget + (income['gem']//200)*100 - spending['gem']
            count = min(budget, wallet['gem']) // 100
            for _ in range(count):
                rank = summon_rarity(rng, pity)
                pity = 0 if rank == 6 else pity + 1
                ranks[rank] += 1
            wallet['gem'] -= count*100
            spending['gem'] += count*100
        if day in CHECKPOINTS:
            yield dict(scenario=name, day=day, attempts=day*attempts, wins=wins, losses=losses,
                       normal_wins=activities['normal'], event_wins=activities['event'],
                       gather_wins=activities['gather'], stage=min(normal,150), level=level,
                       level50_day=milestone, gem_earned=income['gem'], gold_earned=income['gold'],
                       gem_left=wallet['gem'], gold_left=wallet['gold'], fire_ore=wallet['fire'],
                       other_ore=wallet['other_ore'], dust=wallet['dust'], event_pt=wallet['event_pt'],
                       pieces=sum(v for k,v in drops.items() if k.startswith('p')), fire_seals=drops['fire_seal'],
                       human_seals=drops['human_seal'], pulls=sum(ranks.values()), six_stars=ranks[6], pity=pity,
                       hypothetical_duplicate_points_max=10*ranks[6])


def main():
    rows = [row for name,(attempts, rate, budget) in SCENARIOS.items()
            for row in projection(name, attempts, rate, budget)]
    assert len(rows) == 12 and all(r['attempts']==r['wins']+r['losses'] for r in rows)
    with (HERE / 'economy.csv').open('w', newline='') as file:
        out = csv.DictWriter(file, fieldnames=rows[0], lineterminator="\n")
        out.writeheader()
        out.writerows(rows)
    (HERE / 'economy.json').write_text(json.dumps(rows,indent=2)+'\n')


if __name__ == '__main__':
    main()
