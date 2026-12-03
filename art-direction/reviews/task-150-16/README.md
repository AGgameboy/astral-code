# TASK-150-16 — 承認済み共通UIの隔離試遊版

開始HEAD `03f7388a682dcc5f29f587420550eebd157b450c`。TASK-150-16のAG承認は文字組みの意匠と隔離版への実装が対象。固定[TASK-150-08](https://github.com/AGgameboy/astral-code/tree/c5516d48fb66f485e02deeead92813ae239b4516/art-direction/reviews/task-150-08) ZIP本体（SHA-256 `53457752dba4bf39d7a901bdc86f7df6977a3f2071f2750946e803143c040e3b`）と収録296件を照合し、別ディレクトリへ展開した。[承認済みの比較仕様](../task-150-13/README.md)

- [隔離試遊ZIP](astral-code-task-150-16-trial.zip) / [ZIPのSHA-256](ZIP_SHA256.txt) / [収録296件のSHA-256](SHA256SUMS.txt) / [実装差分](trial.patch)
- [390×844pxの文字・一覧撮影](screens/) / [導線の画面撮影](flows/) / [検証ログ](verification.txt) / [一覧・描画フォントの測定値](measurements.json)

## 実装

比較時に注入していた文字規格を隔離版の `ui.css` に組み込み、HTMLの編成見出しを「編成」に統一した。比較スクリプトを実行せずに表示できる。編成・強化・図鑑のユニット一覧を表示している間は、見出しを除く本体・共通ヘッダー・ナビで一覧に影響する文字の継承を除外。5列正方形、レア・Lv・既存表示、カードのタップ・長押しを保持した。背景、ボタン配色、装飾、戦闘・勝敗、原画、召喚処理、保存形式は基準版のものを使用する。

基準版との差分は `trial-137/index.html` と `trial-137/ui.css` の2件。残る294件のSHA-256は一致。ベースのバージョン、Service Workerのキャッシュ名、保存キーは維持。試遊時は以前の試遊版とも異なるlocalhostポートを使用する。PT1〜5の保存と出撃導線は別工程。

## 確認結果

- Chromium／Linux WebKitの320・390・768pxで通常画面・設定・クエスト階層・図鑑詳細・強化と進化・ミッション・ショップ・戦闘と勝敗を検証。設定・下部ナビの44px、長い名前・10桁の残高、召喚ボタンへの到達を確認。共通部品の横位置・幅は一致。一覧画面とその他の画面では承認書体のメトリクスによりヘッダー・ナビの上下寸法に最大1px差が出た。
- 固定版と同じ使い捨てデータを使用し、3一覧のHTML・全要素の位置と寸法・表示スタイルを比較して一致。画素比較は一時スクロールバーを撮影時のみ除外し、RGB各成分4階調・差画素0.5%までを描画丸めとして許容した。図鑑のタップ、編成・強化の長押しは従来通り同じ詳細を開く。
- 単発と10連、開封・続けて引く・再読込、100回天井・重複10Pt・交換150Pt、試遊保存枠、進化・勝敗受領を確認。別localhostオリジンでWorker・IndexedDB・キャッシュの分離、既存側の模擬保存保全、オフライン再読込を確認。
- 390×844pxの戦闘・勝利・敗北について、同じ既存シナリオのTASK-150-06撮影とのJPEG展開画素が一致した。

LinuxのNoto CJK環境では見出しにNoto Serif CJK JP、本文にNoto Sans CJK JPを指定。明朝先頭を存在しないフォント名に置き換え、候補のゴシックで表示可能なことを確認。指定書体が端末にない場合はHiragino Sans、Yu Gothic、Meiryo、sans-serifへ順に代替する。各OSの既存フォントに依存し、字面・字幅・折り返しの差が見込まれる。今回の測定はLinuxの2エンジン。Apple/Windows実機で採用される書体は未検証。フォントファイルの同梱なし。

iPhone/iPad Safari実機、実HTTPS、制作統括の独立操作は未検証。TASK-139/148公開停止を維持し、正式反映・公開・mainマージは実施していない。

## 再現

固定TASK-150-08のZIPと収録SHA一覧を取得し、後者を `before-SHA256SUMS.txt` として保存する。Git、Python Playwright、Pillow、Chromium、Linux WebKitとNoto CJKが必要。

```bash
python -m zipfile -e astral-code-task-150-08-review.zip before
python build.py astral-code-task-150-08-review.zip before-SHA256SUMS.txt isolated
python check-typography.py before isolated/site --out /tmp/task150-16-screens
python check-typography.py before isolated/site --webkit
python check-flows.py isolated/site
python check-flows.py isolated/site --webkit
python check-summon.py isolated/site
python check-summon.py isolated/site --webkit
python check-isolation.py isolated/site
```

WebKitの起動ファイルを指定する場合は `ASTRAL_WEBKIT_EXECUTABLE`。手動試遊では隔離ZIPの展開ルートを127.0.0.1の新規ポートで配信し、同ポートの `/trial-137/` を開く。試験では使い捨てのブラウザ保存領域を使う。

次は制作統括が隔離版を独立検証し、AGが後続工程を判断する。CodexとWorkは次の指示まで待機。
