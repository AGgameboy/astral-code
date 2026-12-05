"""Validate the recorded comparisons and publish the exploration decision."""
import csv
import json
from pathlib import Path

from explore85 import CELLS, read
from limited87 import REFERENCE, qualifies

root=Path('art-direction/reviews/task-150-87')
source=Path('inputs/art-direction/reviews/task-150-85')
labels={'orba':'オルバ','zephyra':'ゼフィラ'}
policies={'wind':'風','nonwind':'非風','blind':'予告無視','avoid':'回避','stance':'構え','receive':'受け'}
records=[]
table=[]
status=[]
n=0


def textnum(seq):
    return '／'.join(map(str,seq))


for boss,cells in CELLS.items():
    decision=json.loads(Path(f'data/{boss}-limited-decision.json').read_text())
    reference=REFERENCE[boss]
    old=json.loads((source/f"data/{boss}-{'-'.join(map(str,reference))}.json").read_text())
    assert decision['reference']['cells']==old['cells'],boss
    selected=decision['candidate']
    for point in decision['points']:
        assert len(point['cells'])==len(cells)
        for stats in point['cells']:
            side,policy=stats['side'],stats['policy']
            observed=read(boss,point['rates'],side,policy)
            control=read(boss,reference,side,policy)
            assert len(observed)==len(control)==20
            assert sum(r['outcome']=='win' for r in observed)==stats['wins']
            assert all(a['seed']==b['seed'] for a,b in zip(observed,control))
            for a,b in zip(observed,control):
                assert json.loads(a['enemy_waves'])[:-1]==json.loads(b['enemy_waves'])[:-1]
            n+=len(observed)
            gained=sum(a['outcome']=='win' and b['outcome']=='loss' for a,b in zip(observed,control))
            lost=sum(a['outcome']=='loss' and b['outcome']=='win' for a,b in zip(observed,control))
            records.append(dict(boss=boss,ratios=textnum(point['rates']),nominal_hit=point['values'][0],
                nominal_burst=point['values'][1],nominal_hp=point['values'][2],
                reference_to_win=gained,reference_to_loss=lost,**stats))
            table.append(f"| {labels[boss]}{side.upper()} | {textnum(point['rates'])} | {policies[policy]} | "
                f"{stats['wins']}/20 | {stats['ordinary_death']}／{stats['burst_death']}／{stats['deadlines']} | {gained}／{lost} |")
    if selected:
        assert qualifies(selected)
        state=f"{labels[boss]}は{','.join(map(str,selected['values']))}（通常／強撃／HP、倍率{textnum(selected['rates'])}%）を候補とした。全方策の最大は{selected['maximum_wins']}/20勝。"
    else:
        state=f"{labels[boss]}は試験した範囲で条件を満たす候補が得られず保留。"
    status.append(state)
assert n==sum(len(p.read_text().splitlines()) for p in Path('data').glob('*.attempts'))
bounds=len(Path('logs/boundary-attempts.log').read_text().splitlines())
assert n+bounds<=1200
with (root/'cells.csv').open('w',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for row in records for k in row)),lineterminator='\n')
    writer.writeheader()
    writer.writerows(records)
base=Path('base').read_text().strip()
result=''.join(status)
grid='\n'.join(table)
(root/'README.md').write_text(f"""# TASK-150-87 — 絶級残課題の限定再探索

{result} 探索{n}戦と境界{bounds}試行の合計は**{n+bounds}／1,200**。今回の勝率は探索値で、正式採用は別工程。

開始HEAD `{base}`。150-86報告・診断・manifestを直接確認。固定81 ZIP・296ファイルを開始前後で照合し、150-85の試作コードSHAと150-86候補manifestに一致する隔離コピーを使用。今回の候補は既存のクエリ設定で起動した。 [150-86独立評価](../task-150-86/README.md) · [固定コードSHA](code-sha256.txt) · [生ログ](data/)

## 探索結果

最初にオルバ245／175／150%、ゼフィラ175／125／100%を測定。各候補の既存A/B全方策に20戦。各編成のseedは150-85探索群を再利用し、基準と150-86で評価した候補の過去20行を読み込んで対応比較した。150-86の独立400戦は本探索の比較群に使用していない。倍率は通常／強撃／HP順。表の敗因は通常被弾／強撃／期限、反転は150-85選択点から勝利へ／敗北へ。期限偏重は全敗北または旧基準から増えた敗北の過半が期限の場合に除外。候補条件は全セル6勝以下、全セル合計で勝例あり、最小全快HP3,510未満の無軽減単発、期限偏重なし。各編成に勝数の下限を置かなかった。

| 編成 | 倍率（%） | 方策 | 勝数 | 敗因 | 対応seedの反転 |
| --- | --- | --- | ---: | ---: | ---: |
{grid}

- **オルバの強撃。** 第一候補は通常3,396、強撃3,413で、同じ軽減前では強撃が17高い。最大は最小全快HP3,510より97低い。最終波の通常と強撃の両方を境界試験し、編成Bの勝数だけを理由とする緩和はしていない。
- **ゼフィラの残課題。** 150-86の独立評価では予告無視がA159/400・B49/400で最多。別100対照のイグニス固有AS温存はA30→3・B7→0、一枠代替は30→1／7→4、炎なしC/Dは各0/100。今回も予告無視・回避を含めて最大を確認。新候補での限定非依存と予告の誘因は未確認で、特定限定を必須とは認定しない。 [既存独立評価](../task-150-86/evaluation.csv) · [限定依存の既存診断](../task-150-86/diagnostics.csv)

## 再現

1. 固定81 ZIPを展開した作業コピー `site/` を作り、同梱 `build85.py` を実行。 `sha256sum -c code-sha256.txt` で照合する。
2. 150-85の `orba-100-100-100-*`、`orba-250-175-150-*`、`zephyra-100-100-100-*`、`zephyra-160-125-100-*` の圧縮CSVを `data/` から参照可能にする。探索のseed表は同梱。基準・既存候補の再戦は不要。
3. Chromium／Playwrightで `python -B boundary87.py`、`python -B limited87.py orba`、`python -B limited87.py zephyra`。結果の生CSV・試行台帳・セル集計を比較する。境界は最終波実値と丸め、盾・弱化／回復、30T最終撃破。 [seed台帳](seeds.json) · [境界・実行ログ](logs/) · [セル集計](cells.csv)

全履歴再集計、全幅回帰、独立400戦とWorkは別工程。150-71／150-30保留、139／148停止。実機・HTTPS・人間試験は未実施。
""")
with Path('WORK_REPORT.md').open('a') as out:
    out.write(f"""
## TASK-150-87 — 絶級残課題の限定再探索

- 開始HEAD `{base[:7]}`。150-86報告と診断を直接確認し、固定81 ZIP・296ファイルと150-85コードSHA／150-86候補manifestを照合。隔離localhost・合成保存で探索{n}戦と境界{bounds}試行、合計{n+bounds}／1,200。既存A/B全方策各20戦と150-85同一seedの既存結果を対応比較。
- {result} オルバの通常／強撃の逆転を解消し、Bの0勝だけを理由とする緩和なし。ゼフィラの予告無視優位とイグニス依存の既存証拠を別記し、正式採用は保留。独立400戦・全幅回帰・全履歴再集計・Workは別工程。固定版・実セーブ・本番・main変更なし。150-71／150-30保留、139／148停止。 [探索・生ログ・再現](art-direction/reviews/task-150-87/README.md)
""")
print(n,bounds,result)
