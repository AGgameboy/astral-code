"""Summarize completed TASK-060 profile windows and the real-time milestones available."""
import argparse
import json
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument('output', type=Path)
parser.add_argument('profile', type=Path)
parser.add_argument('runs', type=Path)
args = parser.parse_args()


def hits(row, begin, end, metric, key='count'):
    def value(position):
        return row[position]['tally'].get(metric, {}).get(key, 0)
    return value(end) - value(begin)


lines = [
    '# TASK-060 省電力候補の計測',
    '',
    '## 個別プロファイル',
    '',
    'Chromium 390×844。5枚配置をまとめて実行した後に攻撃を解決し、図鑑の動く肖像を開く。',
    '音は実タップで有効化。ホームの定常BGMは5秒窓で測定。',
    'JS時間は対象関数内の計測値で、包含関係と計測器の負荷がある。画像ノード数は再デコード回数ではない。',
    '',
    '| 版・演出・回 | 配置時全描画 | 敵味方画像の追加 | 配置処理JS ms | 戦闘Canvas clearRect | 肖像 drawImage | BGMコールバック／5秒 |',
    '| --- | ---: | ---: | ---: | ---: | ---: | ---: |',
]
for row in map(json.loads, args.profile.read_text().splitlines()):
    label = f"{row['version']} {'軽量' if row['low'] else '通常'} #{row['repetition']}"
    render = hits(row, 'before', 'after', 'renderBattle')
    images = hits(row, 'before', 'after', 'battleImageInsertions')
    function = 'renderBattle' if row['version'] == '058' else 'updateBattlePlacement'
    js_ms = hits(row, 'before', 'after', function, 'jsMs')
    clear = hits(row, 'after', 'effects', 'battleclearRect')
    portrait = hits(row, 'effects', 'portrait', 'portraitdrawImage')
    wake = hits(row, 'music_start', 'music_end', 'musicWake')
    lines.append(f'| {label} | {render} | {images} | {js_ms:.2f} | {clear} | {portrait} | {wake} |')

lines.extend([
    '',
    '描画し直す範囲と画像参照の更新頻度は配置操作で減少。Canvasでは通常時の肖像でdrawImageが集中する。',
    '058と同様に軽量設定はCanvasを停止する。通常設定の肖像のフレーム内容と頻度は維持。',
    'CanvasのAPI呼び出し数から描画スレッドやGPUのCPU寄与は確定できない。ホーム音楽は従来80msで固定起床し、060は次の発音の時刻から起床時刻を決める。',
    '',
    '## 実時間の連続試験',
    '',
    'Chromiumの各条件を別ブラウザーで順次起動。5・10・20・30分が目安。各行の実経過を併記。',
    'CPUはCDP TaskDurationの開始差分。フレームp95は各30フレーム標本。JSヒープはデコード済み画像やGPUメモリを含まない。',
    '各試行は戦闘2種、ホーム、召喚を繰り返す。音ありはゲーム設定の既定値、音なしはBGMとSEを0にして実タップ。',
    '',
    '| 条件 | 時点 | 経過秒 | CPU秒 | フレームp95 ms | JSヒープMiB | DOMノード | リスナー | 転送KiB |',
    '| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |',
])
milestones = {}
for file in sorted(args.runs.glob('*.jsonl')):
    with file.open() as stream:
        rows = [json.loads(line) for line in stream if line.endswith('\n')]
    if not rows:
        continue
    baseline = rows[0]['metrics']['TaskDuration']
    for row in rows:
        if row['tag'] not in {'300s','600s','1200s','1800s'}:
            continue
        metrics = row['metrics']
        duration = metrics['TaskDuration'] - baseline
        milestones[file.stem, row['tag']] = duration
        lines.append(f"| {file.stem} | {row['tag']} | {row['seconds']:.1f} | {duration:.2f} | "
                     f"{row['frames']['p95']:.1f} | {metrics['JSHeapUsedSize']/2**20:.2f} | "
                     f"{metrics['Nodes']} | {metrics['JSEventListeners']} | "
                     f"{row['network'].get('encodedBytes',0)/1024:.1f} |")

pairs = []
for (label, tag), base_seconds in milestones.items():
    if label.startswith('058-'):
        new_seconds = milestones.get(('060-'+label[4:], tag))
        if new_seconds is not None and base_seconds:
            change = (1-new_seconds/base_seconds)*100
            pairs.append(f'- {label[4:]} {tag}のレンダラーCPU削減率は {change:.1f}%。')
lines += ['', '### 同条件でのCPU比較', ''] + (pairs or ['比較可能な両版の時点まで計測待ち。'])
lines += [
    '',
    '20%は探索目安。同条件・同時点の両版がそろった試行のみ算出する。',
    'ヘッドレスで別タブを前面に出した後も実際の非表示にならない場合は、個別プロファイルで非表示イベントを合成した。',
    'GPU、温度、電力、iPhoneでの動作は未測定。デスクトップの結果から実機の発熱改善は判断できない。',
]
args.output.write_text('\n'.join(lines)+'\n')
