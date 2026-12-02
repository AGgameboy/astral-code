# TASK-145-05 — 召喚入口の見本との差異修正

開始HEAD `376d84b`。TASK-145-04のREADME・比較・撮影PNGと承認見本を確認。同じ独立版0.1.145-testに召喚入口限定のCSSを適用した。端末の上端セーフエリアを維持し、HTMLの表示データとゲーム処理を維持。再ビルドの差分は入口HTMLのスタイルとWorkerのキャッシュ識別子のみ。

| 390×844px | 修正前 | 修正後 | 承認見本 |
| --- | ---: | ---: | ---: |
| 背景の上端 | 80px | 62px | 約62px |
| タイトル枠の上端 | 90px | 72px | 約73px |
| 人物枠の上端 | 171.84px | 153.84px | 約155px |
| 人物名の枠の上端 | 540.75px | 522.75px | 約524px |
| 排出一覧ボタンの上端 | 659px | 659px | 約659px |
| 背景の縦方向の位置 | 57% | 20% | 台座が人物下に来る見た目 |
| 闇属性文字 | #ddbbff | #efd49c | 古金 |
| 排出一覧の背景・枠 | 紫系 | #0b1529／#d3b77b | 紺／金 |

修正前後はChromiumのDOM実測、見本はPNGの目視座標。[詳細計測](metrics.json)。背景左右の余白と台座の切り取り、ヘッダー・数値の書体とボタン文字の太さには差が残る。現行の共通枠、タップ領域、レスポンシブの背景表示と、実データの可読性を維持した。

Chromium／Linux WebKitの320・390・768pxで44px操作領域、横方向の収まり、1回召喚、続けて10連、単体・一括開封、結果再開、保存分離、ホームと戦闘への遷移を再確認。合成保存のみ。実機・発熱は未検証。統括の独立再試験とAGレビュー待ち。

[比較](comparison.jpg)は左から承認見本、修正前、修正後。[修正後PNG](summon-390x844.png)

```bash
python art-direction/reviews/task-145-05/build.py /tmp/astral-task138-rc.zip /tmp/astral145-fidelity
python art-direction/reviews/task-145-04/check.py /tmp/astral145-fidelity --out /tmp/task145-05-photos
python art-direction/reviews/task-145-04/check.py /tmp/astral145-fidelity --webkit
```

原画変更・画像生成・正式ゲーム変更・実セーブ変更・公開・mainマージは0件。TASK-139の公開停止を維持。
