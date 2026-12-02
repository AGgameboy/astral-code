# TASK-145-04 — 承認済み召喚画面の独立試験実装

開始HEAD `dab93c6`。固定転送 `604edb3a5e97c038d756d2d5a4fe367f89f4fd85` の承認記録・見本・背景の3件と、固定参照 `1be97149cac563f6cf14173b82b49bcfe39bdb03` の19件をGitから読み出し、各マニフェストおよび作業ツリーと照合。背景の承認SHA-256 `f2a0895f5a46e3a8a2db8c9ecc415cf85e420401383fa6e46a37d6eafb0bcbea` と、ビルド内のノクティスの参照一致も確認。

0.1.144-testから独立0.1.145-testを構築。召喚の入口画面だけに祭壇背景とノクティスをCSSで配置し、実データと操作を表示。Workerの収録対象に背景を追加。召喚率、100回天井、消費、重複10Pt／交換150Pt、空の交換リスト、結果と保存処理を維持。

[比較](comparison.jpg)は左から旧版、承認見本、実装後。実装では既存ヘッダーの余白と文字・枠を引き継いだため、見本よりタイトルと人物の上辺が下がる。背景の切り取り位置、属性ラベルの色、排出一覧ボタンの枠も異なる。390×844pxの[実画面](summon-390x844.png)。

ChromiumとLinux WebKitの320・390・768pxで、背景読込、44px操作、横はみ出しと人物枠、提供割合一覧、1回召喚・開封・個別詳細、続けて10連、消費、再読込からの結果再開、一括開封と確認完了、保存キー分離、ホームと戦闘の遷移を確認。一時コンテキスト内の試験データのみ使用。実機・発熱は未検証。

```bash
python art-direction/reviews/task-145-04/build.py /tmp/astral-task138-rc.zip /tmp/astral145-candidate
python art-direction/reviews/task-145-04/check.py /tmp/astral145-candidate --out /tmp/task145-photos
python art-direction/reviews/task-145-04/check.py /tmp/astral145-candidate --webkit
```

画像生成・加工、正式ゲーム・実セーブ変更、公開、mainマージ、課金は0件。TASK-139の公開停止維持。AGレビュー待ち。
