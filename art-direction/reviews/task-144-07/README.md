# TASK-144-07 — 承認済み星界神殿ホーム

開始HEAD `48b3e42c0bbcd83848ce92327f3005f51b06f848`。TASK-144-06転送コミット `673006b9f6019f9f0deb0126496315e8f21914cc` を確認。マニフェスト33件のうち32件は一致し、APPROVAL.mdのみGitHubに保全した既知の別版。既存承認記録を保持。背景PNGのSHA-256は `d5df1387a22337e513b23eb9869d55eaf1c78e2076d6941dd2166d71d584006f`。

0.1.143-testの独立出力を起点に、0.1.144-testのホームで承認背景をバイト一致で配置。見本のグラデーション、背景位置、紋章の補正を適用し、重複する旧CSSの柱・台座を非表示にした。承認見本の配置値を実際のゲーム画面の比率に換算し、検品済み派生WebP 7体を等比表示。イグニス進化後は既存表示。正式ファイルの変更はなく、生成した独立出力の差分は入口HTML、Workerの版と収録対象、承認済みPNGの追加のみ。

[比較画像](comparison.jpg)は左からTASK-143旧ホーム、承認見本、今回のホーム。見本とゲームでは上部枠と進行値が異なる。ゲーム側は実データと既存の設定・ナビ・初回支援表示を使い、人物のサイズと接地位置はこの枠内で合わせた。[390px代表画像](screens/)

ChromiumとLinux WebKitの320×568・390×844・768×1024pxで、背景と紋章の読込み、配置値の選択、縦横比、枠内収まり、44px操作、キャラ切替、編成反映、設定、7入口と復帰を確認。接地と背景光は390pxの撮影結果で目視。闇・無属性、実機と発熱は未検証。合成保存のみ使用。

```bash
python art-direction/reviews/task-144-07/build.py /tmp/astral-task138-rc.zip /tmp/astral144-candidate
python art-direction/reviews/task-144-07/check.py /tmp/astral144-candidate --out /tmp/astral144-photos
python art-direction/reviews/task-144-07/check.py /tmp/astral144-candidate --webkit
```

原画・背景の加工・上書き、画像生成、正式ゲーム・実セーブ・戦闘の変更、公開、mainマージ、追加課金は0回。TASK-139公開停止を維持。正式採用は別承認。
