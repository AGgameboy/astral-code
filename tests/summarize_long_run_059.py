"""Summarize the four TASK-059 loopback Chromium traces."""
import json
from pathlib import Path
import sys

trace,folder=map(Path,sys.argv[1:3])
labels=('057s-normal','057s-low','058-normal','058-low')
milestones=('300s','600s','1200s','1800s')
lines=[
 '# TASK-059 長時間負荷監査','',
 'LinuxのChromiumヘッドレス、390×844px、同一マシン上の4ブラウザープロセス、ループバック配信。'
 '通常戦・降臨を各約10秒、ホーム・召喚を約6秒、離脱計測を約2秒で繰り返した。'
 '実時間を使い、戦闘入力はゲームの配置関数で行った。各条件1走。20分以降に機能回帰の並行負荷がある。'
 '長時間試験では音をユーザー操作で有効化していない。音を有効化した確認は別の短時間プローブ。','',
 '## 5／10／20／30分','',
 'CPUはレンダラーの累積CDP TaskDurationから開始値を引いた秒数。JSヒープは採取時の使用量。'
 'p95は各照会で取得した30フレームの間隔。画像ピクセル数はページ上で読み込み済みの画像の合計で、デコードキャッシュのメモリ使用量は測定していない。'
 '通信はページのCDP計測で、Service Worker内部の先行取得を含まない。','',
 '| 条件 | 時点 | 経過秒 | CPU秒 | JSヒープMiB | フレームp95 ms | DOM数 | JSリスナー | 画像数／MP | ページ転送KiB |',
 '| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |',
]
states={}
for label in labels:
    rows=[json.loads(line) for line in (trace/f'{label}.jsonl').read_text().splitlines()]
    (folder/f'{label}.jsonl').write_text(''.join(json.dumps(row,separators=(',',':'))+'\n' for row in rows))
    states[label]=rows
    for tag in milestones:
        result=next((r for r in rows if r['tag']==tag),None)
        if not result:
            continue
        m=result['metrics']
        cpu=m['TaskDuration']-rows[0]['metrics']['TaskDuration']
        app=result['app']
        lines.append(f"| {label} | {tag} | {result['seconds']:.1f} | {cpu:.2f} | "
                     f"{m['JSHeapUsedSize']/2**20:.2f} | {result['frames']['p95']:.1f} | "
                     f"{m['Nodes']} | {m['JSEventListeners']} | {app['images']}／{app['visibleImagePixelProxy']/1e6:.2f} | "
                     f"{result['network'].get('encodedBytes',0)/1024:.1f} |")
lines+=['','## 画面離脱と非表示','',
        '| 条件 | 離脱標本数 | 離脱後のtimeout／interval／rAFの最大 | 離脱後の稼働アニメ最大 | バックグラウンド／復帰時の状態 | 実行回数 通常／降臨／ホーム／召喚 |',
        '| --- | ---: | --- | ---: | --- | --- |']
for label,rows in states.items():
    exit_rows=[r for r in rows if r['tag']=='after-exit']
    timers='／'.join(str(max((r['app']['timers'][k] for r in exit_rows),default=0)) for k in ('timeout','interval','raf'))
    animation=max((r['app']['activeAnimations'] for r in exit_rows),default=0)
    views='／'.join(next((r['app']['visible'] for r in rows if r['tag']==tag),'未測定') for tag in ('background','resumed'))
    rounds='／'.join(str(rows[-1]['phases'].get(k,0)) for k in ('normal','raid','home','summon'))
    lines.append(f'| {label} | {len(exit_rows)} | {timers} | {animation} | {views} | {rounds} |')
lines+=['','## 30分地点の比較と短時間の音確認','']
for version in ('057s','058'):
    cpu=[]
    for mode in ('normal','low'):
        rows=states[f'{version}-{mode}']
        final=next((r for r in rows if r['tag']=='1800s'),None)
        cpu.append(final['metrics']['TaskDuration']-rows[0]['metrics']['TaskDuration'] if final else None)
    if all(value is not None for value in cpu):
        lines.append(f'- {version}のレンダラー累積CPUは通常{cpu[0]:.2f}秒、軽量{cpu[1]:.2f}秒。'
                     '各1走の値で、同時負荷の揺れを含む。')
probe=folder/'foreground-probe.json'
if probe.exists():
    audio=json.loads(probe.read_text())
    for state in audio:
        assert state['before']['timers']['interval']==1
        assert state['hidden']['timers']['interval']==state['hidden']['timers']['raf']==0
        assert state['after']['timers']['raf']==0
    lines.append('- 短時間の音有効化プローブでは、通常の図鑑で音楽interval 1・肖像rAF 1、軽量で音楽1・rAF 0。'
                 '非表示イベントを合成すると両方0になり、画面離脱後は通常・軽量とも音楽1・rAF 0。'
                 'ヘッドレスではタブを重ねても実際のvisibilityStateが変わらなかったため、非表示は条件を合成した確認。')
lines+=['','フレーム標本、CPU累積、JSヒープ、画像・転送量、タイマー、最終値は条件ごとのJSONLに収録。'
        'ブラウザー内計測には計測自体の負荷、同居プロセス、ガベージコレクションの影響がある。',
        '',
        '## 原因候補と未測定',
        '',
        '- 各ターンの盤面再描画に伴うDOM・画像参照更新と、戦闘や図鑑のCanvas描画は候補。発熱との因果やどの処理が支配的かは確定していない。',
        '- 音を有効にした場合、表示中の音楽は80ms間隔でスケジュールする。短時間のタブ切替・画面離脱結果は別記録。タイマーやCanvasの継続が仕様か停止漏れかを切り分けてから修正候補にする。',
        '- 次の比較では実機で同一ステージ・音量・画面輝度・充電状態、通常／軽量設定をそろえ、表示・非表示・戦闘・ホームを分ける。実機で確認できる場合はSafariの計測値と発熱が始まる時点を記録する。',
        '- GPU、電力、端末温度、実機フレーム、画像デコードキャッシュの使用量は未測定。デスクトップの数値からiPhoneの温度や電池消費は推定していない。',
        '',
        '再現は `python tests/long_run_059_audit.py <検証用ルート> <出力先> --seconds 1800` の後、'
        '`python tests/summarize_long_run_059.py <出力先> art-direction/reviews/task-059`。アプリの性能仕様や画質は変更していない。'
]
(folder/'PERFORMANCE.md').write_text('\n'.join(lines)+'\n')
