"""Summarize existing TASK-150-78 logs without launching battles."""
import csv
import gzip
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median


def quantile(values, fraction):
    ordered = sorted(values)
    return ordered[max(0, math.ceil(len(ordered) * fraction) - 1)] if ordered else ""


def summarize(source, lineup, rows):
    losses = Counter(row["loss_reason"] for row in rows)
    waves = [
        (row, json.loads(row["wave_observations"])[-1])
        for row in rows if row["final_wave_start_hp"]
    ]
    hits = {False: [], True: []}
    bookings = Counter()
    for row, wave in waves:
        final_index = len(json.loads(row["enemy_waves"])) - 1
        for turn in json.loads(row["trace"]):
            if turn["wave"] == final_index:
                for effect in turn["effects"]:
                    if effect[2] > 0:
                        hits[bool(effect[4])].append(effect[2])
        bookings.update(event[1] for event in json.loads(row["raid78_events"]) if event[1])
    for burst, name in [(False, "normal"), (True, "burst")]:
        assert len(hits[burst]) == sum(wave[f"{name}_hits"] for _, wave in waves), (source, lineup)
        assert sum(hits[burst]) == sum(wave[f"{name}_damage"] for _, wave in waves), (source, lineup)
    deadline_hp = [int(row["enemy_hp_remaining"]) for row in rows if row["loss_reason"] == "deadline"]
    winner_hp = [int(row["end_hp"]) for row in rows if row["outcome"] == "win"]
    return {
        "source": source, "lineup": lineup, "n": len(rows), "wins": len(winner_hp),
        "deadline": losses["deadline"], "ordinary_death": losses["ordinary_hp"],
        "burst_death": losses["burst_hp"], "reached_final": len(waves),
        "party_max_hp_min": min(int(row["start_hp"]) for row in rows),
        "final_start_hp_p10": quantile([wave["start_hp"] for _, wave in waves], 0.1),
        "final_turns_median": median([wave["player_turns"] for _, wave in waves]),
        "normal_hits_mean": round(len(hits[False]) / len(waves), 2),
        "burst_hits_mean": round(len(hits[True]) / len(waves), 2),
        "normal_hit_p50": quantile(hits[False], 0.5),
        "normal_hit_p90": quantile(hits[False], 0.9),
        "burst_hit_p50": quantile(hits[True], 0.5),
        "burst_hit_p90": quantile(hits[True], 0.9),
        "burst_hit_max": max(hits[True], default=""),
        "final_heal_mean": round(sum(wave["healing"] for _, wave in waves) / len(waves), 1),
        "partial_mitigation_full_run_mean": round(
            sum(int(row["partial_hit_mitigation"]) for row in rows) / len(rows), 1),
        "winner_end_hp_median": median(winner_hp) if winner_hp else "",
        "deadline_enemy_hp_min": min(deadline_hp, default=""),
        "deadline_enemy_hp_median": median(deadline_hp) if deadline_hp else "",
        "deadline_enemy_hp_max": max(deadline_hp, default=""),
        "bookings_executed": bookings["executed"], "bookings_cancelled": bookings["cancelled"],
    }


def main():
    summaries = []
    for path in sorted(Path(sys.argv[1]).glob("*.csv.gz")):
        if path.name.startswith(("eval-", "tune-", "replace-")):
            groups = defaultdict(list)
            with gzip.open(path, "rt", newline="") as stream:
                for row in csv.DictReader(stream):
                    groups[row["arm"]].append(row)
            summaries.extend(summarize(path.name, lineup, rows) for lineup, rows in sorted(groups.items()))
    if not summaries:
        raise SystemExit("No archived battle data found")
    writer = csv.DictWriter(sys.stdout, fieldnames=list(summaries[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(summaries)


if __name__ == "__main__":
    main()
