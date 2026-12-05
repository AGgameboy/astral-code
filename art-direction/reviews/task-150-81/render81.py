"""Render the evidence summary after all frozen evaluations complete."""
import csv
import json
from pathlib import Path

root=Path('art-direction/reviews/task-150-81')


def records(path):
    with Path(path).open() as handle:
        return list(csv.DictReader(handle))


def browser_summary(engine):
    f=Path(f'logs/browser-{engine}.log')
    lines=f.read_text().splitlines()
    image=sum('image readiness PASS' in line for line in lines)
    click=sum('trusted click PASS' in line for line in lines)
    timeouts=sum('trusted click TIMEOUT' in line for line in lines)
    return f'{engine} 画像準備 {image}/6、通常クリック {click}/6（時間切れ{timeouts}件）'


evaluations=records('evaluation.csv')
maxima=records('maxima.csv')
replacements={row['case']:row for row in records('replacement.csv')}
assert len(evaluations)==30 and len(replacements)==42
routes=json.loads(Path('analysis-witnesses.json').read_text())
names={'orba':'オルバ','zephyra':'ゼフィラ'}
policy={'wind':'風','nonwind':'非風','blind':'予告無視','avoid':'回避','stance':'構え','receive':'受け'}
summary=[]
for row in maxima:
    suffix=row['max_policy'].split('-')[2]
    summary.append(f"{names[row['boss']]}{row['side'].upper()} {row['max_wins']}/400（{row['maximum_pct']}%、{policy[suffix]}）")
browsers='。'.join(browser_summary(x) for x in ('chromium','gtk','wpe'))
verification=[]
for row in evaluations:
    if not (row['case'].endswith('-candidate') or row['case'].endswith('-flame-free')):
        continue
    boss,side,route,*_=row['case'].split('-')
    route=policy.get(route,'炎なし参考')
    verification.append(
        f"| {names[boss]}{side.upper()} | {route} | {row['wins']}/400 | {row['pct']}% | {row['wilson_low']}–{row['wilson_high']}% | {row['ordinary_death']}／{row['burst_death']}／{row['deadline']} | {'保留' if row['deadline_hold']=='True' else '—'} |")
table='\n'.join(verification)
as_lines=[]
for side in 'ab':
    lead='stance' if side=='a' else 'receive'
    arms={'主方策':lead,'イグニス一枠代替':'drop3','固有AS温存':'asoff','色優先変更':'color','炎相性1.50':'affinity'}
    as_lines.append(f"{side.upper()}は"+'、'.join(f"{label}{replacements[f'zephyra-{side}-{arm}']['wins']}勝" for label,arm in arms.items()))
counts=sum(x['ceiling']=='True' for x in maxima)
assert sum(int(row['matches']) for row in records('parity.csv'))==1696
max_turn=max(int(row['max_turn']) for row in evaluations)
decision='両ボスとも正式採用保留'
text=f"""## 独立評価

調整58条件11,600戦の再集計と候補JSONは凍結時のファイルにバイト一致。固定78旧再現1,600戦、独立評価12,000戦（候補5,600、同一編成の基準5,600、炎なし参考800）、別100対照4,200戦、回帰96組を集計した。A/B全登録方策の最大は{'、'.join(summary)}。編成内の全方策が120勝以下の編成は{counts}/4。**{decision}**。独立評価後に候補や方策を変更していない。 [評価](evaluation.csv) · [編成内最大](maxima.csv) · [対照](replacement.csv) · [一致件数](parity.csv)

| ボス・編成 | 方策 | 勝数 | 観測勝率 | Wilson 95%（参考） | 通常／強撃／期限の敗因 | 期限偏重 |
| --- | --- | ---: | ---: | ---: | --- | --- |
{table}

期限偏重は各方策で全敗北の過半が期限、または基準勝ちから転じた敗北の過半が期限の場合。基準との同一seed比較、期限時の敵残HP、勝利時残HP中央値は評価表に収録。独立試験の最大消費ターンは{max_turn}。対象外回帰96組の全項目はランナー時間を除いて一致。最終波以外の波、勝利時の主要報酬は独立同一seedの共通勝利で照合。護りを使った低HP境界では、無軽減で致死に達する被弾を既存の盾・弱化で生存できることを確認。これは全戦闘状態の網羅検証ではない。

ゼフィラ同一seed各100の試験では{'。'.join(as_lines)}。炎なしC/Dは独立参考に保持。既存ログから低HP・封印・癒不足の状態を抽出し、独立ログから最終波で回避なしの勝例・軽減で致死を回避した勝例を記録した。観測勝例だけで限定非依存や人間の攻略可能性を認定しない。 [攻略の証跡](analysis-witnesses.json)

## 保存・ブラウザ

320／390／768、各2ボス。{browsers}。画像と入力を別判定。Chromiumで単独15値、通常被弾、既存構え・受け、遅延、低HP軽減、30T最終撃破、合成保存の競合・中断・二重付与を確認。WPEの残課題と実機・HTTPS・人間試験の未実施を記録する。Workは目標達成後に一括監査、150-71／150-30保留、139／148停止維持。 [ログ](logs/) · [撮影](screens/)
"""
doc=root/'README.md'
current=doc.read_text()
before='凍結済みの隔離試作と再現手順を先に保存する。独立評価と回帰の再取得・公開集計は進行中で、採否は保留。初回環境の一時領域が引き継がれなかったため、固定コミットから候補・方策・seed・コードを復元し、同じ条件で生ログを回収している。'
after='通常攻撃・強撃・HPの単独腕を最終波で実装し、両ボスの通常攻撃1,386を凍結して独立評価した。初回の一時領域が引き継がれなかったため、GitHubの凍結版と同じコード・seedで生ログを取り直し、調整集計のバイト一致を確認した。'
assert before in current
doc.write_text(current.replace(before,after).replace('## 再現',text+'\n## 再現'))
work=Path('WORK_REPORT.md')
with work.open('a') as stream:
    stream.write(f"""
## TASK-150-81 — 絶級基礎ステータス単独調整

- 開始HEAD `538843a`。150-79正本を直接取得し、固定8版各296件を前後照合。過去416 CSV・7,630 seedと新規4,212種の交差ゼロを事前登録して再取得。ゼフィラの適用条件不備は初回調整中に停止し、既存の真偽値に合わせて修正。登録seed・方策を保持し、独立前に両候補通常攻撃1,386とコードSHAを `a5af3b9` に凍結した。一時領域消失から同一条件で生ログを回収し、凍結済み調整集計とのバイト一致を確認した。
- 独立方策の編成内最大は{'、'.join(summary)}。編成条件達成は{counts}/4、{decision}。履歴1,600戦・回帰96組が一致。独立12,000戦と別対照4,200戦の生ログ・期限・攻略経路とイグニス依存を記録。{browsers}。固定版・実セーブ・本番・配信・課金・main変更なし。150-71／150-30保留、139／148停止、Work監査後置。実機・HTTPS・人間試験は未実施。 [成果物・再現](art-direction/reviews/task-150-81/README.md)
""")
