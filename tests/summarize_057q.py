"""Summarize TASK-057Q held-out trials and classify the prior audit's reversals."""
import csv
import json
from collections import Counter
from math import sqrt
from pathlib import Path
from statistics import median


ROOT = Path(__file__).resolve().parents[1] / 'art-direction/reviews'
OUT = ROOT / 'task-057q'
data = json.loads((OUT/'comparison-results.json').read_text())
previous = json.loads((ROOT/'task-057p/balance-results.json').read_text())
BOSSES = ['ヴァルガス','オルバ','ゼフィラ','カグロ','ネーヴァ','エルディア',
          'モルヴァ','アルクス','ルゥナ','ルシオン','ネブラ','ソマ']
ELEMENTS = '炎水風光闇無癒'


def wins(trials):
    return sum(trial[0] for trial in trials)


def summarize(trials):
    n, w = len(trials), wins(trials)
    proportion = w/n
    z = 1.95996398454
    center = proportion + z*z/(2*n)
    radius = z*sqrt((proportion*(1-proportion)+z*z/(4*n))/n)
    low, high = (100*(center+margin*radius)/(1+z*z/n) for margin in (-1,1))
    losses = Counter(row[4] for row in trials if not row[0])
    winning = [row for row in trials if row[0]]
    return [n,w,round(low,2),round(high,2),median(row[2] for row in winning) if winning else '',
            median(row[1] for row in winning) if winning else '',median(row[1] for row in trials),
            losses['normal'],losses['burst'],losses['turnLimit']]


with (OUT/'evaluation-summary.csv').open('w',newline='') as file:
    output = csv.writer(file,lineterminator='\n')
    output.writerow(['mode','stage','option','profile','maxMoves','seedSet','trials','wins',
                     'wilson95LowPct','wilson95HighPct','winnerMedianHp','winnerMedianTurns',
                     'allMedianTurns','lossNormal','lossBurst','turnLimit'])
    def emit(mode,stage,option,profile,run):
        for key,moves,trials in [('fixed',7,run['fixed']),('extra',7,run['extra']),
                                 ('combined',7,run['fixed']+run['extra']),('fixed',4,run['limited'])]:
            output.writerow([mode,stage,option,profile,moves,key,*summarize(trials)])
    for raid in data['raid']:
        for variant in raid['evaluations']:
            for run in variant['runs']:
                emit('raid',raid['id'],variant['index'],run['profile'],run)
        for run in raid['valgasControls'] or []:
            emit('raid',raid['id'],'guardWithoutReserve',run['profile'],{**run,'limited':run['fixedLimited']})
    for event in data['events']:
        for index,variant in enumerate(event['variants']):
            emit('event',event['id'],index,event['profile'],variant)


for event in (row for row in data['events'] if row['id']<=15):
    initial = event['variants'][0]
    for variant in event['variants'][1:]:
        assert all(initial[seed_set]==variant[seed_set] for seed_set in ('fixed','extra','limited'))

groups = {(r['mode'],r['name'],r['stage']):r['trials'] for r in previous['rows'] if r['repeat']==0}
inversions = []
for mode,label in [('normal','通常'),('event','イベント')]:
    landscape = data['landscape'][mode]
    count = 0
    for profile,*_ in previous['groups']:
        for before_id in range(1,len(landscape)):
            before,after = (groups[mode,profile,id] for id in (before_id,before_id+1))
            details = [wins(after[s])-wins(before[s]) for s in (slice(0,5),slice(5,None))]
            if sum(details)<4 or min(details)<=0:
                continue
            a,b = landscape[before_id-1:before_id+1]
            boundary = a['group']!=b['group']
            attribute = a['elements'][-1]!=b['elements'][-1]
            category = ('章境界' if boundary else '同章')+'・'+('最終敵の属性差あり' if attribute else '最終敵は同属性')
            chars=lambda values: ''.join(ELEMENTS[i] for i in values)
            inversions.append((label,profile,f'{before_id}→{before_id+1}',category,
                               f'{chars(a["elements"])}→{chars(b["elements"])}',f'{wins(before)}→{wins(after)}'))
            count+=1
    assert count==(33 if mode=='normal' else 5),(mode,count)
counts=Counter((r[0],r[3]) for r in inversions)
lines=[
    '# TASK-057Q 難易度候補の比較',
    '',
    '057Pの0.1.57-testを使用。ゲーム本体の数値・報酬・所持は維持し、候補は隔離したブラウザー内だけで適用した。'
    '降臨絶級の候補選択は36シード。選択に使用しない固定100・追加100シードを各編成・各ボスへ適用した。'
    '最大7配置を熟練相当とし、固定100シードの最大4配置も比較。操作速度・予告の理解・心理は入っていない。',
    '',
    '## 絶級12ボス',
    '',
    'HP、報酬と既存属性を維持した。通常ダメージ、強撃、攻撃間隔・強撃周期を候補とした。'
    '別の予告対処案は、強撃ターンに防御技、弱体、または有利属性4パネルのいずれもないときだけ強撃を増幅する。'
    '対処条件は試験内の仮判定で、ゲームへの実装は未承認。',
    '',
    '| ボス | 2編成 | 現行勝数 各200 | 最良候補勝数 各200 | 予告対処案勝数 各200 |',
    '| --- | --- | ---: | ---: | ---: |',
]
eligible=0
for raid,boss in zip(data['raid'],BOSSES,strict=True):
    by_index={row['index']:row for row in raid['evaluations']}
    def scores(index):
        return [wins(run['fixed']+run['extra']) for run in by_index[index]['runs']]
    results=scores(raid['best'])
    eligible+=all(30<=x<=40 for x in results)
    strings=['／'.join(map(str,scores(i))) for i in (0,raid['best'],raid['tactical'])]
    lines.append('| '+' | '.join([boss,'／'.join(raid['lineup']),*strings])+' |')
lines+=['',
    f'両方の編成で指定の15〜20%を満たした最良候補は{eligible}/12。勝率の差が同じボスでも編成に依存した。'
    '倍率を一律に上げる案は採用候補とせず、有利属性の強攻撃で予告を崩す猶予や防御の再使用間隔を個別に試す。',
    '',
    '編成はユニットIDで固定し、進化対象はLv70、その他はLv50を上限とした。'
    '編成間で一部のユニットを共有するため、コアを入れ替えた代替編成の検証は今後も必要。',
    '',
]
for profile,ids in data['profiles'].items():
    lines.append(f'- {profile}　{", ".join(map(str,ids))}')
lines+=['','### ヴァルガスの水耐久と防御温存','',
        '| 条件 | 水耐久1 固定／追加 | 水耐久2 固定／追加 |','| --- | ---: | ---: |']
v=data['raid'][0]
for row in v['evaluations'][:3]:
    values=[f'{wins(g["fixed"])}/100 ／ {wins(g["extra"])}/100' for g in row['runs']]
    lines.append(f'| 強撃×{row["option"]["burst"]:.2f}・温存方策 | '+' | '.join(values)+' |')
values=[f'{wins(g["fixed"])}/100 ／ {wins(g["extra"])}/100' for g in v['valgasControls']]
lines.append('| 現行強撃・通常被弾にも防御技を使用 | '+' | '.join(values)+' |')
lines+=['',
    '057Pで勝てなかった比較編成に対して、水を複数入れた耐久編成では強撃を下げる前に攻略が成立した。'
    '0.90／0.85倍は採用候補としない。満たすべき意図は攻略の確立と新しい15〜20%目標の両方で、同一条件で検討する。',
    '',
    'ボス別候補番号・調整試行はJSON、固定／追加別の勝数・Wilson 95%信頼区間、勝利時の残HP／ターン中央値、全試行のターン中央値、通常被弾・強撃・上限到達による敗因と4配置差はCSVに収録。',
    '',
    '## イベント60面',
    '',
    '1〜15面は入口として維持。比較は現行、16面以降の被弾×1.25、×1.45／×1.65（36面以降の攻撃間隔を最低2ターンまで短縮）、'
    '段階案（16〜35×1.20、36〜50×1.60、51〜60×1.85、36面以降の短縮と無属性以外のボスに属性障壁）。各面は固定／追加100シードずつ。',
    '',
    '| Lv25中間編成 | 現行 | ×1.25 | ×1.45 | ×1.65 | 段階案 |',
    '| --- | ---: | ---: | ---: | ---: | ---: |',
]
for l,h in ((1,15),(16,35),(36,50),(51,60)):
    collection=[e for e in data['events'] if e['profile']=='mid' and l<=e['id']<=h]
    nums=[sum(wins(e['variants'][i]['fixed']+e['variants'][i]['extra']) for e in collection) for i in range(5)]
    lines.append(f'| {l}〜{h} | '+' | '.join(f'{val}/{len(collection)*200}' for val in nums)+' |')
lines+=['',
    '比較案は報酬を維持する。Lv50混成と4配置の差、HP・ターン・敗因もCSVに記録。'
    '入口の各案の結果が同一であることを照合した。中後半は段階案を優先して手動比較し、特に相性のあるボスの障壁を確認する。',
    '',
    '## 057Pの逆転候補の分類',
    '',
    '属性差は最終敵で分類し、前衛を含む属性順も併記。相性の因果を示すには同一編成で属性を固定した追試が必要。',
    '',
    '| 方式 | 章境界・属性差あり | 章境界・同属性 | 同章・属性差あり | 同章・同属性 |',
    '| --- | ---: | ---: | ---: | ---: |',
]
for mode in ('通常','イベント'):
    lines.append('| '+' | '.join([mode,*[str(counts[mode,k]) for k in ('章境界・最終敵の属性差あり','章境界・最終敵は同属性','同章・最終敵の属性差あり','同章・最終敵は同属性')]])+' |')
lines+=['','| 方式 | 編成 | 前後 | 分類 | 敵の属性順 | 勝数／10 |','| --- | --- | --- | --- | --- | ---: |']
lines+=['| '+' | '.join(row)+' |' for row in inversions]
lines+=['', '## 中級採取と通し進行', '',
    'Lv1→50を初期1,500Gから中級採取だけで上げる理論下限は、属性鉱3で32勝、属性鉱4で28勝。'
    '増量後の制約は不足8,300Gを1勝300Gで得ること。星塵45に対し各2。',
    '実際の開放条件を使い、初期編成の通常1〜40と必要な採取を二つのシードで通した。負けたときに交互に属性を採取し、'
    '素材があれば編成順に強化する簡易方策。採取報酬を試験内に反映し、ゲーム保存は行っていない。',
    '',
    '| シード | 中級鉱 | 到達面 | 通常挑戦 | 採取挑戦（中級） | 最終Lv（編成順） |',
    '| ---: | ---: | ---: | ---: | ---: | --- |']
for trial in data['progression']:
    actions=trial['trial']
    gather=sum(row[0]=='gather' for row in actions)
    middle=sum(row[:2]==['gather',2] for row in actions)
    levels='／'.join(str(v) for v in trial['levels'].values())
    lines.append(f'| {trial["seed"]} | {trial["ore"]} | {trial["stage"]} | {len(actions)-gather} | {gather}（{middle}） | {levels} |')
lines+=['',
    '理論下限と通しの差はゴールド、複数属性、強化先の順序に依存。進行試験は2シードで、所要時間の実機測定は未実施。',
    '',
    '[統計・信頼区間と敗因](evaluation-summary.csv) · [固定／追加シードと全試行](comparison-results.json)',
]
(OUT/'BALANCE.md').write_text('\n'.join(lines)+'\n')
