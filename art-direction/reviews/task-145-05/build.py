"""Apply the approved-view fidelity CSS to the isolated TASK-145 build."""
import argparse
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('task145', HERE.parent/'task-145-04'/'build.py')
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)


def build(archive, output):
    base.build(archive, output)
    trial = output/'trial-137'
    index = trial/'index.html'
    source = index.read_text()
    assert source.count('</head>') == 1
    index.write_text(source.replace('</head>', '<style>'+(HERE/'fidelity.css').read_text()+'</style></head>'))
    worker = trial/'sw.js'
    source = worker.read_text()
    assert 'v0145-task145' in source
    worker.write_text(source.replace('v0145-task145','v0145-task145-05'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('archive', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    build(args.archive,args.output)
