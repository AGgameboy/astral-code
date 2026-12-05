"""Render independently observed outcomes and separate design/quality judgments."""
import csv
from pathlib import Path

root=Path('art-direction/reviews/task-150-86')


def table(file):
    with Path(file).open() as stream:
        return list(csv.DictReader(stream))


def browser(engine):
    lines=Path(f'logs/browser-{engine}.log').read_text().splitlines()
    images=sum('image readiness PASS' in line for line in lines)
    inputs=sum('trusted click PASS' in line for line in lines)
    timeouts=sum('trusted click TIMEOUT' in line for line in lines)
    return f'{engine} 画像{images}/6・通常入力{inputs}/6（入力時間切れ{timeouts}）'


jp={'orba':'オルバ','zephyra':'ゼフィラ','wind':'風','nonwind':'非風','blind':'予告無視',
    'avoid':'回避','stance':'構え','receive':'受け'}
e=table('evaluation.csv')
d={r['case']:r for r in table('diagnostics.csv')}
p={r['case']:r for r in table('paired.csv')}
maxima=table('maxima.csv')
summary='、'.join(f"{jp[r['boss']]}{r['side'].upper()} {r['wins']}/400（{r['pct']}%、{jp[r['case'].split('-')[-1]]}）"
                 for r in maxima)
whole=sum(r['ceiling']=='True' for r in maxima)
good=sum(int(r['wins'])<=120 for r in e)
rows=[]
for r in e:
    _,boss,side,policy=r['case'].split('-')
    rows.append(f"| {jp[boss]}{side.upper()} | {jp[policy]} | {r['wins']}/400 | {r['pct']}% | "
                f"{r['wilson_low']}–{r['wilson_high']}% | {r['ordinary_death']}／{r['burst_death']}／{r['deadlines']} |")
policy_table='\n'.join(rows)
bs='。'.join(browser(e) for e in ('chromium','gtk','wpe'))
save_count=Path('logs/saves.log').read_text().count('aborted save, exclusions PASS')
threshold_count=Path('logs/browser-chromium.log').read_text().count('boundary PASS')
quality_status=Path('logs/quality-status.log').read_text().strip()
bounds=Path('logs/browser-chromium.log').read_text()
assert 'chromium 390 orba ordinary boundary PASS' in bounds and 'chromium 390 orba orba-burst boundary PASS' in bounds
assert save_count==3 and threshold_count==10,quality_status
history=Path('logs/input-audit.log').read_text().splitlines()[0]
first=Path('base').read_text().strip()
prereg=Path('prereg-sha').read_text().strip()
dependencies=[]
for side in 'ab':
    group='diagnostic-zephyra-'+side
    dependencies.append(f"{side.upper()}は候補{d[group+'-candidate']['wins']}勝、固有AS温存{d[group+'-no-as']['wins']}勝、"
                        f"イグニス一枠代替{d[group+'-replacement']['wins']}勝")
flame=f"C {d['diagnostic-zephyra-c']['wins']}/100、D {d['diagnostic-zephyra-d']['wins']}/100"
low_sides=[]
for boss in ('orba','zephyra'):
    b=[r for r in e if r['case'].startswith(f'eval-{boss}-b-')]
    low_sides.append(f"{jp[boss]}Bの勝数は方策別で{'／'.join(r['wins'] for r in b)}、"
                     f"最終波に回避なしの勝数は{'／'.join(r['final_no_evade_wins'] for r in b)}")
head='。'.join(low_sides)
paired='。'.join(f"{jp[boss]}{side.upper()}は新規敗北{p[f'diagnostic-{boss}-{side}-candidate_vs_baseline']['new_losses']}件のうち"
                f"期限{p[f'diagnostic-{boss}-{side}-candidate_vs_baseline']['deadline_new_losses']}件"
                for boss in ('orba','zephyra') for side in 'ab')
raw_full=sum(int(r['raw_at_least_full']) for r in e)
effective_full=sum(int(r['effective_full_hp_death']) for r in e)
rows=[]
for r in e:
    if r['case'].startswith('eval-orba-'):
        rows.append(f"| {r['case']} | {r['normal_hits']} | {r['normal_effective_median']}／{r['normal_effective_max']} | "
                    f"{r['burst_hits']} | {r['burst_effective_median']}／{r['burst_effective_max']} |")
orba_table='\n'.join(rows)
readme=f"""# TASK-150-86 — 逆方向難化候補の独立評価・品質検証

**両ボスの正式採用は保留。** 編成内の最大観測勝率は{summary}。上限30%以下は{good}/14セルで、全方策を満たした編成は{whole}/4。候補は150-85のオルバ3,465／3,413／51,255、ゼフィラ2,218／2,438／30,820。独立後の数値・方策変更は行っていない。 [独立評価](evaluation.csv) · [編成内最大](maxima.csv)

開始HEAD `{first}`。150-81のZIP SHAと296ファイル、150-85の差分・コードSHA・探索3,960行と境界4試行を照合。全履歴は1回集計（{history}）。新規群と過去seedの交差ゼロを確認し、候補・編成・方策・コードSHA・独立群を `{prereg}` に固定して再取得後に開始。 [事前登録](prereg/) · [候補manifest](manifest.txt) · [コードSHA](code-sha256.txt)

## 独立400戦の結果

観測勝率の上限は各セル120勝。下限なし。95% Wilson区間は参考。敗因は通常被弾／強撃／期限の順。

| 編成 | 方策 | 勝数 | 観測勝率 | 95% Wilson | 敗因 |
| --- | --- | ---: | ---: | ---: | --- |
{policy_table}

## 別判定

ゼフィラAの予告無視と回避は観測上限超過。オルバは数値条件を満たしたが、Bの攻略経路と強撃表示の意味は保留。

- **オルバの強撃と予告。** 通常3,465は強撃3,413より52高い。同じ軽減なら通常の方が重い。Chromiumで通常・強撃の名目値、実効被弾、強撃予定時に「強撃」を出す表示を確認。予告は攻撃種類を示すが、より重い通常打撃に注意を向ける表示はない。表示された強撃に防御を温存する判断と実際の危険度が逆転するため品質上は保留。
- **期限と全損。** 共通seed各100の候補対基準比較では{paired}。全敗北の過半または新規敗北の過半が期限の場合を期限偏重として各表に記録。独立主評価の最終波で、被弾成立時の名目値が編成の全快HP以上の件数は{raw_full}、全快から実効被弾で致死に達した件数は{effective_full}。低HPや連続消耗での敗北は別で、全戦闘状態の不可避性は未証明。 [期限・置換・勝敗反転](paired.csv)
- **Bの攻略経路。** {head}。150-85の各0/20は有限試行の観測値。勝率上限と攻略の成否は別判定とし、盾・弱化で致死を回避した勝例をseedとともに保存した。 [勝ち筋](routes.json)
- **ゼフィラの予告・限定依存。** 予告無視と回避・構え・受けの勝敗反転は主評価の同一編成・同一seedで比較した。予告無視方策の各100戦では{'。'.join(dependencies)}。炎なし参考は{flame}。固有AS温存と一枠代替で勝数が下がり、炎なし2経路は0勝だった。この試験から限定非依存は確認できない。自動試験の結果から人間の攻略可能性は判定しない。 [追加診断](diagnostics.csv)

オルバの軽減後被弾を独立ログから集計した。中央値と最大値には、盾・弱化・属性障壁などが異なる実際の選択結果が含まれる。

| セル | 通常被弾数 | 通常の中央値／最大 | 強撃被弾数 | 強撃の中央値／最大 |
| --- | ---: | ---: | ---: | ---: |
{orba_table}

## 品質検証と再現

320／390／768で両ボスを確認。{bs}。画像準備と通常入力を別に判定。GTKは初回320幅で画像準備が時間切れし、戦闘集計完了後に再試行。WPEは320幅オルバの通常入力が時間切れ。Chromiumの境界{threshold_count}件は攻撃順・予告・盾／弱化と回復・30T最終撃破、合成保存は3幅で競合・中断・二重報酬を確認。固定版対候補の通常／中級／採集／下位／対象外96組は投入条件と保存結果・報酬を照合し、ランナー時刻を除き一致。 [回帰表](parity.csv) · [ログ](logs/) · [画面証跡](screens/)

1. 固定150-81 ZIPを `fixed/` に展開し、別の `site/` を作成。 `python -B build85.py site` または同梱差分を適用し、`manifest.txt` と `code-sha256.txt` を照合。
2. 固定済み `prereg/plan.json` を `verified-plan.json`、`prereg/runner86.py` を作業ディレクトリ直下にコピーする。作業場所に `data/` と `screens/` を作成し、Playwright／Chromiumで `python -B runner86.py 0 1`、続けて `python -B aggregate86.py`。全履歴台帳を再現する場合は開始HEADのGitツリーと台帳の入力ファイルを用意し、`prereg/audit86.py` を使う。
3. 品質は `python -B browser86.py chromium`、環境に応じ `gtk86.sh` と `python -B browser86.py wpe`。保存試験は `python -B save86.py site /path/to/task-150-44/units.csv --out screens`。

Workは待機。新探索は開始していない。正式採用、実機、HTTPS、人間試験は別工程。150-71／150-30保留、139／148停止を維持。
"""
(root/'README.md').write_text(readme)
with Path('WORK_REPORT.md').open('a') as out:
    out.write(f"""
## TASK-150-86 — 逆方向難化候補の独立評価・品質検証

- 開始HEAD `{first[:7]}`。固定81 ZIPと296件、150-85差分・コード・探索3,960行／境界4試行、全履歴seedを1回照合。候補と独立seedを `{prereg[:7]}` に事前登録し、再取得後に開始。固定候補はオルバ3,465／3,413／51,255、ゼフィラ2,218／2,438／30,820。独立5,600戦の編成内最大は{summary}。条件達成{good}/14セル、{whole}/4編成。正式採用は両ボス保留。
- オルバは通常の名目値が強撃より52高く、強撃表示と実効威力の意味を別審査。{head}。ゼフィラは予告対応と固有AS／代替／炎なしを診断。追加1,400戦、回帰96組一致、保存は3幅で確認。{bs}。独立後変更・新探索なし。固定版・実セーブ・本番・main変更なし。150-71／150-30保留、139／148停止、Work待機。 [集計・生ログ・再現](art-direction/reviews/task-150-86/README.md)
""")
