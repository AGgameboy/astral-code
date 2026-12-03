# TASK-150-08 — 最終意匠審査の残存差異修正

開始HEAD `6a9c3963740634c95e2e6db1a1d32ff243ef2aff`。TASK-150-07が取得した[TASK-150-06審査ZIP](https://github.com/AGgameboy/astral-code/tree/552b9262851331d9b7b3592249f2e87e5fbe3bd7/art-direction/reviews/task-150-06)を基盤に、本体SHA-256 `ec820bff0831ab78ec29295b1daed2d67b37a5c852e015ba93dcf658d7d640b2` と展開296件を照合。変更点は `trial-137/ui.css` のみで残り295件は一致。

## 成果物

- [審査ZIP](astral-code-task-150-08-review.zip) / [ZIPハッシュ](ZIP_SHA256.txt) / [収録296件のハッシュ](SHA256SUMS.txt) / [CSS差分](review.patch)
- [4状態の比較](quest-comparison.jpg) / [有効・無効の測定値](quest-colors.json) / [検証ログ](verification.txt)
- [PT1〜5の編成](design-party.jpg) / [出撃前編成](design-quest.jpg) / [編成見本HTML](design-party.html) / [出撃前見本HTML](design-quest.html)

## 紫色の確認

ストーリー（12）、降臨難易度（14）、素材採取（16）、撤退後の一覧（39）で、解放済みと未解放を同時に表示した。前版の実測では両方に同じ紫系グラデーションが適用され、無効時だけ不透明度が0.57だった。紫色は共通ボタンから継承された旧意匠と判断し、通常のクエストカードだけを紺・古金へ統一。無効時の減光と未解放テキスト、敵属性・相性表示、進行や消費の条件を維持。撤退はブラウザの実際の確認を承認して一覧へ戻った状態を撮影した。

## 編成の設計見本

前版と同じHTML/CSSから真の共通ヘッダーと下部ナビを複製し、既存編成の枠・編成HP・リーダースキル・種族シナジー・ユニット一覧・ソートを残した。サンプル所有ユニットは使い捨てデータ。PT1〜5を置き、出撃前編成からPT選択・編集に移動し、同じ出撃前画面へ戻るリンクを付けた。ゲーム内の実行ボタン、PT切替・編成・出撃・保存は設計範囲。見本HTML/CSSはゲームZIPに収録していない。

## 確認結果

- 既存の共通UI・召喚回帰をChromium/Linux WebKitの320・390・768pxで実行し、操作領域、共通座標、導線、召喚の天井・Pt・再開、保存分離を確認。別localhostオリジンでWorker・IndexedDB・キャッシュの分離とオフライン再読込を確認。
- Chromiumで静的見本の320×568、390×844、768×1024pxを測定。横溢れなし、設定・ナビ・戻るの静的操作領域は44px以上、一覧と戻るリンクを保持。短い画面では通常の縦スクロールで見本末尾まで到達できる。
- 390×844pxのホーム、召喚入口、戦闘、勝利、敗北はTASK-150-06の撮影JPEGと展開画素が一致。

実機Safari、実HTTPS、破損セーブ、制作統括の独立操作は未検証。正式反映・公開・mainマージは未実施。TASK-139/148の公開停止を維持し、制作統括の独立審査後にAGの意匠判断を待つ。Workは待機。

## 再現

固定TASK-150-06のZIPと収録SHA一覧を取得し、一覧は `before-SHA256SUMS.txt` として参照。Linux上のPython Playwright、Chromium、WebKitを使用する。サイトルート `before` には前版を変更せず展開する。

```bash
python -m zipfile -e astral-code-task-150-06-review.zip before
python build.py astral-code-task-150-06-review.zip before-SHA256SUMS.txt revised
python check-review.py before revised/site comparison
python check.py revised/site
python check.py revised/site --webkit
python check-summon.py revised/site
python check-summon.py revised/site --webkit
python check-isolation.py revised/site
```

見本HTMLを直接起動する場合、見本2点と `party-preview.css` を隔離コピーの `trial-137/` 内に置き、別localhostオリジンで表示する。元ZIPや正式ゲームへ追加しない。WebKitの代替起動ファイルは `ASTRAL_WEBKIT_EXECUTABLE` を使う。
