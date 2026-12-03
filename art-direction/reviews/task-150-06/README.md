# TASK-150-06 — 共通UI独立審査の指摘修正

開始HEAD `25caaf9451fe5e710d54b520e518fe1a185433d8`。TASK-150-05で使用された固定TASK-150-04審査ZIP（SHA-256 `2c52af5e2d938d8d28065c0d34d514b7cd892038d93045f57bffd70299c4603a`）を再利用し、アーカイブ本体と296件を再照合。今回の差分は `trial-137/ui.css` のみ。残る295件はTASK-150-04と同一。

## 成果物

- [審査専用ZIP](astral-code-task-150-06-review.zip) / [ZIPのSHA-256](ZIP_SHA256.txt) / [収録296件のSHA-256](SHA256SUMS.txt)
- [CSS差分](review.patch) / [検証ログ](verification.txt) / [実画面39枚](screens/)
- 既存34状態の同条件比較 [1](comparison-1.jpg) / [2](comparison-2.jpg) / [3](comparison-3.jpg) / [4](comparison-4.jpg) / [5](comparison-5.jpg)
- [PT1〜5選択](party-presets.jpg) / [出撃前編成](quest-preparation.jpg) / [見本のHTML](party-mockup.html)

## 修正内容

通常画面のタイトル、戻る・確認・選択・強化・進化・召喚結果・設定の主な操作、一覧枠、詳細パネル、ダイアログを共通の紺・古金に揃えた。選択中は明るい枠と内側の線、無効時は既存の減光を使う。属性色、レアリティの枠・印、警告は既存の意味色を使用。ホームと召喚入口の承認済み背景・立ち絵・相対配置を保全。戦闘・波間・勝敗の専用レイアウトに追加CSSを適用しない。

PT1〜5と出撃前編成は既存ユニット素材を使った別ファイルの設計見本。選択中のPT、共通編成に戻る経路、出撃の配置を提示する。審査用ゲームの操作・保存機能には組み込んでいない。ゲームZIPに見本は含まない。

## 確認結果

- Chromium／Linux WebKitで320・390・768pxの全ケースが合格。共通ヘッダーと下部ナビの通常画面間の座標、44pxの操作領域、長い名前と10桁残高、画像・ボタンの見切れ、正方形一覧、設定・戻る導線、勝敗UIを確認。召喚は320×568pxも確認した。
- 召喚率0.1%／12%／35%／52.9%、天井100回、重複10Pt、交換150Pt、単発・10連・開封・再読込、保存枠と勝敗報酬の回帰を確認。別localhostオリジンでWorker・DB・キャッシュの分離、既存側模擬データの保全、オフライン再読込も確認。
- 390×844pxの比較で、ホーム・召喚入口・戦闘・勝利・敗北のJPEG展開画素がTASK-150-04と一致。

既存34状態をChromium 390×844pxで再撮影し、TASK-150-04と対比。追加撮影は素材不足、戦闘設定、降臨波間、撤退確認のキャンセル後・承認後の5状態。降臨波間は使い捨て進行で既存の決着処理を実行し、自動遷移タイマーを検証中のみ停止した。撤退確認はブラウザ標準のダイアログで、実際の確認文言と2つの分岐を検証。ページの撮影にはブラウザのダイアログ自体が含まれない。

未撮影・未検証は、空の許可リストのため成立しないPt交換実行確認、破損セーブの復旧画面、PT5組・出撃前編成の実操作、iOS/iPadOS実機の安全領域・発熱・実HTTPS、制作統括の独立操作。TASK-139/148の公開停止を維持する。正式ゲーム・実セーブ・固定原本・原画は変更せず、公開・mainマージは行っていない。

## 再現

[TASK-150-04の固定版](https://github.com/AGgameboy/astral-code/tree/b8c9bfca1ac9e0c72c9a9b889562484e784d9797/art-direction/reviews/task-150-04)から審査ZIPと収録SHA一覧を取得する。SHA一覧は `before-SHA256SUMS.txt` として指定。Python、Git、Playwrightと両ブラウザの実行環境を用意し、新規ディレクトリを出力に指定する。

```bash
python build.py astral-code-task-150-04-review.zip before-SHA256SUMS.txt /tmp/astral150-06
python check.py /tmp/astral150-06/site --out /tmp/astral150-06-screens
python check-summon.py /tmp/astral150-06/site --out /tmp/astral150-06-screens
python check-extra.py /tmp/astral150-06/site /tmp/astral150-06-screens
python check.py /tmp/astral150-06/site --webkit
python check-summon.py /tmp/astral150-06/site --webkit
python check-isolation.py /tmp/astral150-06/site
```

各試験は127.0.0.1の空きポートと使い捨てブラウザを使用。Chromiumの既定実行ファイルは `/usr/bin/chromium`。WebKitの代替Playwright起動ファイルを使う場合は `ASTRAL_WEBKIT_EXECUTABLE` で指定できる。見本は追加撮影スクリプトが一時的なテストサイトルートへコピーして撮影する。ブラウザで見る場合は同じテストサイトで `/party-mockup.html` と `/party-mockup.html?view=quest` を開く。

次は制作統括が差分・撮影・導線を独立審査し、AGが完成意匠を判断する。Codexは確認結果に基づく次の指示まで待機。Workは待機。
