"""Freeze or verify the seeded comparison input before launching any battles."""
import argparse
import csv
import gzip
import hashlib
import io
from pathlib import Path

HEAD = "0d36f7ce4be374f81a7fc166b4e67ad58030fc54"
NEW_SEEDS = [4000037 + 7919 * i for i in range(100)]


def read(path, raw):
    data = gzip.decompress(raw) if path.suffix == ".gz" else raw
    reader = csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline=""))
    has_seed = "seed" in (reader.fieldnames or [])
    rows = list(reader)
    return has_seed, rows


def main(args):
    tree = {path: meta.split()[2] for meta, path in (
        line.split("\t") for line in args.tree.read_text().splitlines())}
    previous = set()
    registration = {}
    manifest = []
    for path in sorted(tree):
        if not path.endswith((".csv", ".csv.gz")):
            continue
        file = args.inputs / path
        if not file.exists():
            assert "/task-150-63/" in path or any(
                path.endswith(x) for x in ("/historical-workspace.csv", "/historical-github.csv",
                                           "/workspace-exclusions.csv")), path
            manifest.append([path, HEAD, tree[path], "", "design/derived audit table", "", "", ""])
            continue
        raw = file.read_bytes()
        sha = hashlib.sha256(raw).hexdigest()
        blob = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
        assert tree[path] == blob, path
        has_seed, rows = read(file, raw)
        unique = set()
        if has_seed:
            unique.update(int(row["seed"]) for row in rows)
            previous.update(unique)
            if path.endswith("/task-150-59/seeds.csv"):
                for row in rows:
                    registration.setdefault(row["cohort"], []).append(int(row["seed"]))
        manifest.append([path, HEAD, blob, sha, "included" if has_seed else "no seed column",
                         len(rows), len(unique), " ".join(map(str, sorted(unique)))])
    assert previous == set(sum(registration.values(), [])) and len(previous) == 230
    assert len(set(NEW_SEEDS)) == 100 and not previous & set(NEW_SEEDS)
    old = registration["registered130"]
    assert len(old) == 130
    tables = {
        "historical-inputs.csv": [["path", "source_commit", "git_blob", "sha256", "status",
                                   "rows", "distinct_seeds", "seeds"], *manifest],
        "seeds.csv": [["cohort", "seed"], *[(group, s) for group, seeds in (
            ("old30", old[:30]), ("task52-100", old[30:]),
            ("task59-100", sorted(previous - set(old))), ("new100", NEW_SEEDS)) for s in seeds]],
    }
    for name, rows in tables.items():
        stream = io.StringIO(newline="")
        csv.writer(stream, lineterminator="\n").writerows(rows)
        if args.verify:
            assert (args.output / name).read_bytes() == stream.getvalue().encode()
        else:
            (args.output / name).write_bytes(stream.getvalue().encode())
    print(f"{len(manifest)} inventory paths; {sum(row[4]=='included' for row in manifest)} with seed; "
          f"{len(previous)} historical seeds; {len(NEW_SEEDS)} new; intersection 0")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tree", type=Path)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--verify", action="store_true")
    main(parser.parse_args())
