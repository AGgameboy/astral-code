# TASK-150-13 — 文字組み再審査とユニット一覧の復元

開始HEAD `29e83710d3205aedd5704e4ca108a8e0f3e506fe`。AGの訂正を優先し、編成・強化・図鑑のユニット一覧を文字組み比較の対象から外した。固定[TASK-150-08](https://github.com/AGgameboy/astral-code/tree/c5516d48fb66f485e02deeead92813ae239b4516/art-direction/reviews/task-150-08)のZIP本体SHA-256 `53457752dba4bf39d7a901bdc86f7df6977a3f2071f2750946e803143c040e3b` と収録296件に一致する既存展開を使用した。

## 比較資料

- [前後比較1](comparison-1.jpg) / [前後比較2](comparison-2.jpg) / [前後比較3](comparison-3.jpg) / [前後比較4](comparison-4.jpg)
- [候補書体の比較](heading-options.jpg) / [画面・一覧の個別撮影](screens/) / [描画フォントと一覧の照合値](measurements.json)
- [通常入口の編成見本](design-party.html) / [クエスト経由の編成見本](design-quest.html)
- [比較CSS](type-study.css) / [比較適用コード](type-study.js) / [検証ログ](verification.txt)

## 審査範囲

- 一覧は基準版の同じHTML、5列の正方形アイコン、文字書式、書体、色、位置、表示項目をそのまま使用。TASK-150-11候補の名前・HPの追加、カード配置と列数の変更を比較レイヤーから削除した。編成・強化・図鑑の一覧画面では独立した見出しのみを比較し、一覧と親要素からの文字の継承も遮断した。詳細画面へは従来の操作で移動する。
- ホーム・編成・強化・図鑑・召喚・クエスト・ショップ・設定を前後で比較。見出しはNoto Serif CJK JPとゴシック代替を候補として保持し、本文の候補はNoto Sans CJK JP。変更の対象は一覧の外の文字階層・余白・表記。Noto CJKはSIL OFL 1.1で、フォントファイルは同梱していない。 [前回の文字規格](../task-150-11/README.md)
- 静的見本の通常入口・クエスト経由はいずれも画面名「編成」。クエストへ戻るリンクを維持。PT切替、保存、出撃は設計段階。

## 検証

- ChromiumとLinux WebKitの320・390・768px（高さ844px）で同一の使い捨てデータを使用。編成・強化・図鑑それぞれで固定基準・明朝候補・ゴシック代替を比較し、一覧のHTML、全要素の座標・寸法、対象の算出済みスタイルが一致。5列、正方形カード、既存の表示項目を確認した。
- 一覧の画像比較は一時表示のスクロールバーを撮影時のみ除外。描画丸めを考慮し、RGB各成分2階調以内かつ差のある画素0.5%以内で判定した。Chromiumで記録した最大差は1階調、差のあった画素は1描画あたり最大18画素。既存のレアリティ枠と文字の重なりも基準版と同じ。
- 図鑑のタップ、編成・強化の長押しで同じユニットの詳細へ開くことを確認。ほかの比較画面では横溢れ、ヘッダーの長い名前と10桁の数値、設定・ナビ44px、召喚ボタンへの到達を確認。明朝候補からゴシックへの代替表示と、編成見本の往復リンクも確認した。

比較レイヤーは検証ページのみに適用。背景・装飾・ボタン配色・原画・ゲーム機能・保存・固定基準ZIPを保持。実機Safari、実HTTPS、制作統括の独立操作は未検証。公開、正式反映、mainマージは別工程。TASK-139/148の公開停止を維持する。次は制作統括が比較を審査し、AGが一覧以外の文字候補を判断する。CodexとWorkは次の指示まで待機。

## 再現

固定TASK-150-08のZIPと収録SHA一覧を取得し、照合して `site/` に展開する。Python Playwright、Pillow、Chromium、Linux WebKit、Noto CJKを用意する。

```bash
python -m zipfile -e astral-code-task-150-08-review.zip site
python check.py site --out /tmp/astral150-13-screens
python check.py site --webkit
```

実行時に別localhostオリジンと3つの使い捨てブラウザコンテキストを使う。WebKitの代替起動ファイルは `ASTRAL_WEBKIT_EXECUTABLE` を指定。見本を直接開く場合は `trial-137/` の隔離コピーにHTML2点、`party-preview.css`、`type-study.css` を隣接配置する。
