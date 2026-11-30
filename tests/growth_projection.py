"""Independent TASK-049 proposal model. No game state or imports."""
from math import ceil, comb

LEVEL_BANDS = ((20, 1, 0), (35, 2, 1), (50, 3, 2))
DROPS = {"初級": (1, 1, 100), "中級": (2, 1, 180), "上級": (3, 2, 240)}
BONUS = 0.25


def costs(start):
    if not 1 <= start <= 50:
        raise ValueError("Level must be 1–50")
    attribute = common = 0
    previous = 1
    for level, attr_cost, common_cost in LEVEL_BANDS:
        steps = max(0, level - max(previous, start))
        attribute += steps * attr_cost
        common += steps * common_cost
        previous = level
    return attribute, common, (50 - start) * 200


def runs(start, tier, starting_gold=1500, *, waive_early_ore=False, waive_common=False):
    attribute, common, gold = costs(start)
    if waive_early_ore:
        attribute -= max(0, 20 - start)
    if waive_common:
        common = 0
    attr_drop, common_drop, gold_drop = DROPS[tier]
    minimum = max(ceil(common / common_drop), ceil(max(0, gold - starting_gold) / gold_drop))
    cap = max(minimum, ceil(attribute / attr_drop))
    expected = 0.0
    for battles in range(cap):
        missing = attribute - battles * attr_drop
        if battles < minimum:
            expected += 1
        else:
            expected += sum(
                comb(battles, hits) * BONUS**hits * (1 - BONUS)**(battles - hits)
                for hits in range(min(battles + 1, max(0, missing)))
            )
    return expected, cap


def main():
    assert costs(1) == (94, 45, 9800)
    assert costs(20) == (75, 45, 6000)
    assert costs(35) == (45, 30, 3000)
    assert costs(50) == (0, 0, 0)
    assert all(runs(50, tier) == (0, 0) for tier in DROPS)
    for start in (1, 20, 35, 50):
        for tier in DROPS:
            expected, guarantee = runs(start, tier)
            print(f"Lv{start}→50 {tier}: {expected:.2f} expected / {guarantee} guaranteed")
    for tier in DROPS:
        expected, guarantee = runs(1, tier, 9800)
        print(f"Gold covered, Lv1→50 {tier}: {expected:.2f} expected / {guarantee} guaranteed")
    for name, option in (("B", {"waive_early_ore": True}), ("C", {"waive_common": True})):
        for tier in DROPS:
            expected, guarantee = runs(1, tier, **option)
            print(f"Option {name}, Lv1→50 {tier}: {expected:.2f} expected / {guarantee} guaranteed")


if __name__ == "__main__":
    main()
