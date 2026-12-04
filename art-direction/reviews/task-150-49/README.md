# TASK-150-49 — HP成長試作の未解決回帰切り分け

開始HEAD `6456590d669e0ec12e9b96ea69aa4ede28856977`。固定150-39と試作150-47は既存の隔離展開を再利用し、各試験を独立したlocalhostポートと使い捨てのブラウザ保存で実施した。照合済みのZIP・全296ファイルは [開始時](integrity-before.log) と [終了時](integrity-after.log) のログに記録。2版間の差分は `trial-137/index.html` と `trial-137/sw.js` の2件で、残294件は同一。製品コードと両試験入力は読み取り専用として扱った。

## WebKitのクリック安定待ち

Playwright 1.62.0、Linux WebKit 26.5（WPE headless）、高さ844px、モバイル・タッチエミュレーションで、TASK-150-18巡回の操作と6500ms制限をそのまま実行。観測用の別コピーは失敗後にDOMと描画を記録し、失敗を維持した。固定・試作とも320pxの設定、390pxの強化一覧のイグニス（Lv50）でクリック前の `visible, enabled and stable` 待ちが時間切れ。768pxは固定が全巡回を通過し、試作は設定で時間切れ。320pxで両版の設定が失敗したことから、設定ボタンの事象自体は試作に固有と判断できない。発生率や768pxでの版差はこの試行数では確定できない。 [固定ログ](base-flow.log) · [試作ログ](site-flow.log)

| 幅 | 固定150-39 | 試作150-47 |
| --- | --- | --- |
| 320px | 設定ボタン、0フレーム | 設定ボタン、0フレーム |
| 390px | 強化一覧のLv50カード、1フレーム | 強化一覧のLv50カード、1フレーム |
| 768px | 巡回完走 | 設定ボタン、1フレーム |

- 失敗直後の約800msを100ms間隔で9回採取。全5件でボタン矩形は一定。中央のヒット対象はボタン自身またはそのアイコン。ページは可視・フォント読込済みで、`document.getAnimations()` は空。390pxは矩形 `[88.1875,223.5,67.203125,67.203125]` と撮影JPEGが両版で一致。 [固定DOM・撮影](base-flow/) · [試作DOM・撮影](site-flow/)
- Playwrightの安定判定には描画フレーム間の矩形比較が必要。時間切れ位置と失敗後の0〜1回の `requestAnimationFrame` は、DOMの幾何変化より、WebKitで安定性を判定する描画フレームが得られない状況を支持する。DOM採取は失敗後なので、待機中の全フレームやWPE内部の発生条件までは確定していない。
- 同じモード・幅・タイムアウトの静的ボタンは両エンジンとも9/9件クリック成功。WebKitでは観測窓内に25〜36フレーム。WPEの全ページ一律の障害は再現しなかった。GTK対照は実行環境の `liblzo2.so.2` 不足で起動できず、別ポート実装・実機への一般化は保留。 [静的対照ログ](static-control.log) · [GTK起動ログ](gtk-probe.log)

## 期間ミッション

TASK-150-31の旧テストは開始直前に「期間限定ミッション（試作）は開催期間外です。」の完全一致を要求する。現行の固定150-39と試作150-47は同一の `trial.js` で、開催IDごとに開催予定・開催中・開催終了・復刻を出し、受領猶予と期限切れを状態別に表示する。旧文言が消えた理由は、この状態別表示への仕様変更。旧文言の判定は成功扱いにしていない。

独立の状態試験は固定／試作 × Chromium 156.0.8078.79／Linux WebKit 26.5 × 320／390／768pxの12条件すべて合格。開始1ms前の開催予定と現地時差、開始ちょうどの獲得、猶予終了1ms前の受領ボタン、期限ちょうどの失効と書込みなし、別IDでの復刻獲得と期限後の書込みなしを確認した。期限状態を作る短い合成試験と、既存処理による勝利・保存を使う試験を含む。 [固定Chromium](base-chromium-states.log) · [試作Chromium](site-chromium-states.log) · [固定WebKit](base-webkit-states.log) · [試作WebKit](site-webkit-states.log)

既存の150-39総合試験はChromiumで両版・全幅合格。時刻取得異常、旧保存、受領原子性と別タブ、復刻と恒久初回報酬の独立性を確認した。WebKitの初回総合試験は両版とも390pxの復刻受領ボタンで安定待ち時間切れ。状態試験合格と実クリックの結果は分けて記録する。 [固定Chromium](base-chromium-schedule.log) · [試作Chromium](site-chromium-schedule.log) · [固定WebKit](base-webkit-schedule.log) · [試作WebKit](site-webkit-schedule.log)

同じ制限・実クリック・アサーションのまま、他のWebKit試験と並走させずに再実行したところ、両版で320／390／768pxすべて合格した。試作は `growthTrial=both` で実行した。初回の復刻受領クリック失敗は残しており、実行の直列化だけで一般巡回まで解消するか、並走が原因かは未確定。 [固定WebKit再試験](base-webkit-retest.log) · [試作WebKit再試験](site-webkit-retest.log)

## 残件と受入条件

PT移行・別タブ競合、召喚、72降臨報酬、終焉境界の証跡はTASK-150-47の専用回帰ログを参照した。今回は期間ミッションに必要な保存・初回報酬だけ再試験し、他の専用試験は再実行していない。新たに特定した未解決点は、一般巡回と総合スケジュールのWebKit実クリックが条件によって安定待ちで失敗すること。個別回帰合格で一般巡回の失敗を解消済みとは判断しない。 [前回の専用回帰ログ](../task-150-47/logs/)

次の受入は、描画環境の変更を独立変数にして、両版・同じ幅・同じ試験手順で通常入力を繰り返し、全操作・状態・保存アサーションを完走すること。待機が止まった際はクリック開始からのフレームと矩形を取得し、元のWPEでの失敗と別実行環境を区別する。強制クリック、待機時間延長だけの対処、アサーション削除は採用しない。旧文言への製品側修正は不要で、現行仕様を検証するテストを使う。実機・HTTPSは未検証。正式採用の判断は保留。Work待機、150-30保留、TASK-139／148停止を維持する。

## 再現

固定ZIPと試作ZIPをそれぞれ専用ディレクトリに展開し、以下の `SITE` に片方ずつ指定。PlaywrightのLinux WPEが通常のランチャーで開けない場合は、環境に合う実行ファイルを `ASTRAL_WEBKIT_EXECUTABLE` に指定する。テストはlocalhostの未使用ポートを使う。 `OUT` は書込み可能な専用出力先。

```sh
python -B verify_inputs.py FIXED.zip FIXED-SHA256SUMS.txt FIXED_SITE TRIAL.zip TRIAL-SHA256SUMS.txt TRIAL_SITE
python -B probe.py SITE OUT/flow
python -B check_static.py --iterations 3
python -B compare_mission_states.py SITE --out OUT/states-chromium
python -B compare_mission_states.py SITE --webkit --out OUT/states-webkit
python -B check_schedule.py SITE --out OUT/schedule-chromium
python -B check_schedule.py SITE --webkit --out OUT/schedule-webkit
python -B retest_schedule.py SITE OUT/schedule-retest
```

`retest_schedule.py` は失敗した幅の例外を記録し、後続幅でも同じアサーションを実行する。いずれかの幅が失敗すると終了コードは1。試作のHP成長と終焉を併用した状態も見る場合は `--growth-both` を追加する。 `probe.py` は失敗を幅別に集める診断用で、合否はログを参照する。
