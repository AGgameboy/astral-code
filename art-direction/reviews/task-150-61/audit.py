"""Audit historical seed overlap without running battles or changing registrations."""
from argparse import ArgumentParser
from collections import Counter
from csv import DictReader, DictWriter
from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha1, sha256
from io import StringIO
from pathlib import Path
import gzip
import shutil


@dataclass
class Table:
    raw: bytes
    payload: bytes
    columns: list
    seeds: list
    rows: int

    @classmethod
    def read(cls, path):
        raw = path.read_bytes()
        payload = gzip.decompress(raw) if path.suffix == ".gz" else raw
        records = DictReader(StringIO(payload.decode("utf-8-sig"), newline=""))
        columns = records.fieldnames or []
        rows = list(records)
        seeds = [int(row["seed"]) for row in rows] if "seed" in columns else []
        return cls(raw, payload, columns, seeds, len(rows))

    @property
    def blob(self):
        return sha1(f"blob {len(self.raw)}\0".encode() + self.raw).hexdigest()

    @property
    def digest(self):
        return sha256(self.raw).hexdigest()

    @property
    def payload_digest(self):
        return sha256(self.payload).hexdigest()


def csv_paths(root):
    return sorted(p for p in root.rglob("*") if p.is_file() and p.name.endswith((".csv", ".csv.gz"))
                  and not set(p.relative_to(root).parts) & {".git", ".codex", ".aws", ".agents"})


def save(path, records):
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = DictWriter(file, fieldnames=list(records[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


def numbers(values):
    return " ".join(map(str, sorted(set(values))))


def verify(args):
    upstream = args.upstream
    evidence = args.output
    trial = upstream / "art-direction/reviews/task-150-59"
    log = (trial / "logs/seed-registration.log").read_bytes()
    assert sha1(f"blob {len(log)}\0".encode() + log).hexdigest() == "8dc5d906b9ea65480defa07febfe6e3fa89ef012"
    first, *listed = log.decode().splitlines()
    assert first == "Historical CSV paths with seed column 142 distinct prior seeds 130 new overlaps 0"
    assert len(set(listed)) == 27
    registration = trial / "seeds.csv"
    with registration.open(newline="", encoding="utf-8") as file:
        pairs = [(r["cohort"], int(r["seed"])) for r in DictReader(file)]
    known = {s for cohort, s in pairs if cohort == "registered130"}
    new = {s for cohort, s in pairs if cohort != "registered130"}
    assert len(pairs) == 230 and len(known) == 130 and len(new) == 100 and not known & new
    assert new == {2000003 + 7919 * i for i in range(100)}

    tree = {}
    for line in args.tree.read_text().splitlines():
        metadata, path = line.split("\t")
        tree[path] = metadata.split()[-1]
    origins = {}
    remote = []
    remote_seeds = set()
    for path in csv_paths(upstream):
        rel = path.relative_to(upstream).as_posix()
        table = Table.read(path)
        assert tree[rel] == table.blob, rel
        excluded_trial = rel.startswith("art-direction/reviews/task-150-59/")
        status = ("150-59 registration, not historical combat"
                  if excluded_trial else "historical seed column" if table.seeds else "no seed column")
        if status == "historical seed column":
            origins.setdefault(table.digest, []).append(rel)
            remote_seeds.update(table.seeds)
        remote.append(dict(path=rel, source_commit=args.commit, git_blob=table.blob, sha256=table.digest,
                           status=status, seed_column="seed" if "seed" in table.columns else "",
                           rows=table.rows, seed_count=len(table.seeds), distinct_seeds=len(set(table.seeds)),
                           new_intersection=numbers(set(table.seeds) & new) if not excluded_trial else "excluded"))

    manifest = []
    excluded = []
    old_seeds = set()
    for path in csv_paths(args.workspace):
        rel = path.relative_to(args.workspace)
        if rel.parts[0] in {evidence.relative_to(args.workspace).parts[0], "astral61"}:
            continue
        table = Table.read(path)
        original = "/workspace/" + rel.as_posix()
        reason = ("150-59 registration or same-trial output" if rel.parts[0] == "astral59"
                  else "no seed column" if "seed" not in table.columns else "")
        if reason:
            excluded.append(dict(path=original, reason=reason))
            continue
        assert table.seeds, original
        old_seeds.update(table.seeds)
        sources = origins.get(table.digest, [])
        if not sources:
            snapshot = Path("local-evidence") / rel
            target = evidence / snapshot
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, target)
        else:
            snapshot = Path(sources[0])
        manifest.append(dict(path=original, original_log_listed="yes" if original in listed else "no",
            observed_mtime_utc=datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).isoformat(),
            source_commit=args.commit if sources else "", source_path=snapshot.as_posix(),
            source_kind="same bytes in branch snapshot" if sources else "local original bytes archived",
            other_matching_repository_paths=" | ".join(sources[1:]), git_blob=table.blob, sha256=table.digest,
            decoded_sha256=table.payload_digest, bytes=len(table.raw), seed_column="seed", rows=table.rows,
            seed_count=len(table.seeds), distinct_seeds=len(set(table.seeds)), seeds=numbers(table.seeds),
            new_intersection=numbers(set(table.seeds) & new)))

    for key in ("sha256", "decoded_sha256"):
        counts = Counter(row[key] for row in manifest)
        for row in manifest:
            row[key + "_copies"] = counts[row[key]]
    assert len(manifest) == 142 and sum(r["original_log_listed"] == "yes" for r in manifest) == 27
    assert old_seeds == known and remote_seeds == known and not old_seeds & new
    save(evidence / "historical-workspace.csv", manifest)
    save(evidence / "workspace-exclusions.csv", excluded)
    save(evidence / "historical-github.csv", remote)
    print("workspace paths", len(manifest), "listed", len(listed), "additional", len(manifest)-len(listed))
    print("workspace distinct bytes", len({r["sha256"] for r in manifest}),
          "distinct decoded bytes", len({r["decoded_sha256"] for r in manifest}))
    print("workspace matched to repo", sum(bool(r["source_commit"]) for r in manifest),
          "local-only", sum(not r["source_commit"] for r in manifest))
    print("historical git CSVs", len(remote)-1, "with seeds", sum(r["status"] == "historical seed column" for r in remote))
    print("excluded workspace CSVs", len(excluded))
    print("historical distinct seeds", len(old_seeds), "repo distinct seeds", len(remote_seeds),
          "registered new", len(new), "intersection", len(old_seeds & new))


def replay(args):
    trial = args.upstream / "art-direction/reviews/task-150-59"
    with (trial / "seeds.csv").open(newline="", encoding="utf-8") as file:
        rows = list(DictReader(file))
    known = {int(row["seed"]) for row in rows if row["cohort"] == "registered130"}
    new = {int(row["seed"]) for row in rows if row["cohort"] != "registered130"}
    assert len(rows) == 230 and len(known) == 130 and len(new) == 100
    historical = set()
    with (args.output / "historical-workspace.csv").open(newline="", encoding="utf-8") as file:
        manifest = list(DictReader(file))
    for row in manifest:
        root = args.upstream if row["source_commit"] else args.output
        table = Table.read(root / row["source_path"])
        assert table.digest == row["sha256"] and table.payload_digest == row["decoded_sha256"], row["path"]
        assert table.rows == int(row["rows"]) and len(table.seeds) == int(row["seed_count"]), row["path"]
        assert numbers(table.seeds) == row["seeds"] and not set(table.seeds) & new, row["path"]
        historical.update(table.seeds)
    assert len(manifest) == len({row["path"] for row in manifest}) == 142 and historical == known
    print("Replay from preserved source bytes: 142 paths, 130 historical seeds, 100 new, 0 intersections")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path)
    parser.add_argument("upstream", type=Path)
    parser.add_argument("tree", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("commit")
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    (replay if args.replay else verify)(args)
