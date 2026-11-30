"""Summarize completed TASK-060 profile windows and the real-time milestones available."""
import argparse
import json
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument('output', type=Path)
parser.add_argument('profile', type=Path)
parser.add_argument('runs', type=Path, nargs='+')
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
    '音は実タップで有効化。ホームの定常BGMは5秒窓で測定。実移動後の通常／軽量を各2回実行した。',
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
    '配置時の全描画は5→0回、敵味方画像の追加は25→0件。同期JS時間は両版の範囲が重なった。',
    '通常の戦闘CanvasのclearRectは33→23–24回。通常時の肖像にはdrawImageが集中する。',
    '058と同様に軽量設定はCanvasを停止する。通常設定の肖像のフレーム内容と頻度は維持。',
    'ホームBGMのコールバックは5秒あたり63→21–22回。配置と音楽の更新頻度は下がったが、',
    'プロセス全体で支配的な処理は、各APIの呼び出し頻度とJS時間だけでは確定できない。',
    '',
    '## 実時間の連続試験',
    '',
    'Chromiumの各条件を別ブラウザーで順次起動。5・10・20・30分が目安。各行の実経過を併記。',
    'CPUはCDP TaskDurationの開始差分。フレームp95は各30フレーム標本。JSヒープはデコード済み画像やGPUメモリを含まない。',
    '各試行は戦闘2種、ホーム、召喚を繰り返す。音ありはゲーム設定の既定値、音なしはBGMとSEを0にして実タップ。',
    '',
    '| 条件 | 時点 | 経過秒 | CPU秒 | フレームp95 ms | JSヒープMiB | DOMノード | リスナー | 転送KiB | 通常／降臨／ホーム／召喚 |',
    '| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |',
])
milestones = {}
for file in sorted(file for directory in args.runs for file in directory.glob('*.jsonl')):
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
        phases = '／'.join(str(row['phases'].get(name,0)) for name in ('normal','raid','home','summon'))
        lines.append(f"| {file.stem} | {row['tag']} | {row['seconds']:.1f} | {duration:.2f} | "
                     f"{row['frames']['p95']:.1f} | {metrics['JSHeapUsedSize']/2**20:.2f} | "
                     f"{metrics['Nodes']} | {metrics['JSEventListeners']} | "
                     f"{row['network'].get('encodedBytes',0)/1024:.1f} | {phases} |")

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
    'Chromiumヘッドレスで別タブを前面に出しても実際の非表示は確認できなかった。',
    '個別プロファイルの非表示イベント合成では両版・両設定でタイマーとrAFが0になった。',
    'GPU、温度、電力、iPhoneでの動作は未測定。デスクトップの結果から実機の発熱改善は判断できない。',
]
args.output.write_text('\n'.join(lines)+'\n')
