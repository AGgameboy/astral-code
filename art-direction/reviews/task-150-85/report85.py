"""Assemble the completed exploration and its reproducibility receipts."""
import csv
import hashlib
import json
import re
from pathlib import Path
from zipfile import ZipFile
from explore85 import CELLS, HP

root=Path('art-direction/reviews/task-150-85')
base=Path('base').read_text().strip()
files=sorted(Path('data').glob('*.json'))
decisions=[json.loads(Path(f'data/{boss}-decision.json').read_text()) for boss in CELLS]
points=[json.loads(f.read_text()) for f in files if not f.name.endswith('-decision.json')]
attempts=sum(len(p.read_text().splitlines()) for p in Path('data').glob('*.attempts'))
boundary=len(Path('logs/boundary-attempts.log').read_text().splitlines())
assert sum(d['total'] for d in decisions)==attempts
assert 0<attempts+boundary<=4000
assert sum(20*len(CELLS[p['boss']]) for p in points)==attempts
labels={'orba':'オルバ','zephyra':'ゼフィラ'}
ordering={(d['boss'],tuple(p)):i for d in decisions for i,p in enumerate(d['points'])}
points.sort(key=lambda p:(p['boss'],ordering[p['boss'],tuple(p['rates'])]))
doc=[]
for d in decisions:
    boss=d['boss']
    zero='、'.join('/'.join(map(str,rate)) for rate in d['observed_zero']) or 'なし'
    c=d['candidate']
    choice=('候補なし、保留' if c is None else f"探索候補 {'/'.join(map(str,c['rates']))}%（最大{c['maximum_wins']}/20勝）")
    own=[p for p in points if p['boss']==boss]
    if c:
        params='-'.join(map(str,c['rates']))
        wins='、'.join(f"{r['side'].upper()} {r['policy']} {r['wins']}/20" for r in c['cells'])
        choice+=f"。実値 {'／'.join(map(str,c['values']))}、設定 `raid85={boss}-{params}`。{wins}。"
        if d.get('defense_witnesses'):
            choice+=f"盾・弱化で致死を回避し、最終波で回避が発生しなかった勝ち筋を異なるseed {len(d['defense_witnesses'])}件で確認。"
        if not all(any(r['side']==side and r['wins'] for r in c['cells']) for side in 'ab'):
            choice+=" 勝例を得ていない編成の攻略経路は独立評価で確認する。"
    else:
        candidates=[p for p in own if p['maximum_wins'] and p['max_raw']<3510
                    and not any(r['deadline_heavy'] for r in p['cells'])]
        if candidates:
            best=min(candidates,key=lambda p:p['maximum_wins'])
            choice+=f"。単発・期限の判定を通過した非0勝点の最小最大勝数は{best['maximum_wins']}/20"
            if best['maximum_wins']<=6:
                choice+="。一部編成の攻略経路はこの標本から確認できなかった"
    coarse=sum(all(r%25==0 for r in point) for point in d['points'])
    doc.append(f"- **{labels[boss]}**。{len(d['points'])}点・{d['total']:,}戦。全セル観測0勝点は {zero}%。{choice}。粗グリッド405点中{coarse}点を測定。未探索は残り{405-coarse}粗点と下表にない近傍点。")
summary='\n'.join(doc)
grid='\n'.join(
    f"| {labels[p['boss']]} | {' / '.join(map(str,p['rates']))} | {' / '.join(map(str,p['values']))} | {p['maximum_wins']}/20 | "
    + ('はい' if p['observed_zero'] else '—')+' | '+('はい' if any(d['boss']==p['boss'] and d['candidate'] and d['candidate']['rates']==p['rates'] for d in decisions) else '—')
    + f" | {sum(c['deadline_heavy'] for c in p['cells'])} |"
    for p in points)
root.mkdir(parents=True,exist_ok=True)
with (root/'cells.csv').open('w',newline='') as out:
    rows=[]
    for p in points:
        for c in p['cells']:
            rows.append(dict(boss=p['boss'],hit_rate=p['rates'][0],burst_rate=p['rates'][1],hp_rate=p['rates'][2],
                base_hit=p['values'][0],base_burst=p['values'][1],base_hp=p['values'][2],**c))
    names=list(dict.fromkeys(field for row in rows for field in row))
    writer=csv.DictWriter(out,fieldnames=names,lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
hashes={path:hashlib.sha256(Path(path).read_bytes()).hexdigest()
        for path in ('site/trial-137/index.html','site/trial-137/sw.js','build85.py','explore85.py','runner81.py','seeds.json')}
(root/'code-sha256.txt').write_text(''.join(f'{h}  {p}\n' for p,h in hashes.items()))
text=f"""# TASK-150-85 — 逆方向難化探索

開始HEAD `{base}`。150-83と150-84の承認範囲で、150-81凍結候補の最終波（通常1,386、強撃1,950、HPオルバ34,170／ゼフィラ30,820）を基準に両ボス2.00／2.00／1.50倍から開始した。探索・対照{attempts:,}戦、境界{boundary}試行、合計**{attempts+boundary:,}／4,000**。 [正本](../task-150-83/README.md) · [セル別集計](cells.csv) · [生ログ](data/)

{summary}

## 実測点

倍率順は通常／強撃／HP。勝数は登録済みのA/B方策のセル別最大。全セル0勝は各セル20戦での観測値。探索判定は最大6勝、既存の防御による勝ち筋と最終波回避なしの勝例、無軽減単発の安全余裕、期限偏重を別々に確認した。編成別の最低勝数は設けず、全セル0勝点は除外した。期限偏重は全敗北または共通seedの基準勝ちから転じた敗北の過半が期限の場合。倍率・編成・方策・各被弾・回復・残HP・期限残HPは各CSVの行と監査イベントに残した。

| ボス | 倍率（%） | 実値 | 最大勝数 | 全セル0勝 | 探索候補 | 期限偏重セル数 |
| --- | --- | --- | --- | --- | --- | ---: |
{grid}

高威力側で複数点を比較し、観測0勝から通常・強撃・HPを緩和。粗刻みの近傍を±5／10ポイントで比較した。固定編成の最小全快3,510以上の無軽減単発を持つ点は探索限り。隣の倍率に勝率を外挿しなかった。比較済みの点とseedを再利用した。追加方策は登録せず、150-81のオルバ3・ゼフィラ4方策を両編成に適用。オルバに候補が得られず共通予算が残る場合は、通常250%・強撃175%を保ったままHP150%を追加対照として測り、HP125%近傍との差と期限敗因を確認する。探索での候補は別工程の独立評価対象で、正式採用は別承認。

## 再現と検証

固定150-81のZIPを直接取得し、ZIP SHAと296件のmanifestを照合して別ディレクトリ `site/` に展開する。本ディレクトリの `build85.py`、`explore85.py`、固定ランナーと境界用ファイルを作業ディレクトリ直下に置く。PlaywrightとChromiumを用いる。最終波への適用・整数丸め、盾と弱化・回復上限、30Tでの最終撃破をChromiumの合成保存で検証。探索開始前後に固定81の同じmanifestを照合。差分は隔離版のHTML・SW。 [コードSHA-256](code-sha256.txt) · [差分](trial.patch) · [実行ログ](logs/)

```sh
mkdir -p data logs
python -B build85.py site
sha256sum -c code-sha256.txt
python -B boundary85.py
python -B explore85.py orba
python -B explore85.py zephyra
python -B extra85.py
python -B review85.py
```

seedはこの探索専用に4編成各20個を等差生成し、同一編成内で共有した。 [seed台帳](seeds.json)

全履歴再集計、全幅ブラウザ、独立400戦、保存・報酬・下位難度の本回帰は最終候補固定後の別工程。150-71／150-30は保留、139／148は停止、Work待機。
"""
(root/'README.md').write_text(text)
work=Path('WORK_REPORT.md')
with work.open('a') as stream:
    stream.write(f"""
## TASK-150-85 — 逆方向難化探索の隔離実行

- 開始HEAD `{base[:7]}`。150-83／84承認と150-81凍結値から、通常／強撃／HPを両ボス2.00／2.00／1.50倍で開始。固定81のZIP・296件を前後照合し、別localhost・合成保存で最終波の適用、丸め、防御回復、30T最終撃破を確認。探索・対照{attempts:,}戦と境界{boundary}試行で総{attempts+boundary:,}／4,000。全登録方策を各20戦、編成内共通seedで比較。
- {' '.join(line[2:].replace('**','') for line in doc)} 観測0勝点は候補対象外。独立評価・全幅ブラウザ・全履歴再集計・本回帰は別工程。固定版・実セーブ・本番・配信・課金・main変更なし。150-71／150-30保留、139／148停止、Work待機。 [探索表・生ログ・再現](art-direction/reviews/task-150-85/README.md)
""")
