# TASK-150-11 — 通常画面の文字組み比較

開始HEAD `e163a49d6f9721e2be09be004498e61ae74795d5`。AGの訂正を優先し、対象を文字組み、一覧の情報配置、編成名称に限定した。TASK-150-10の意匠合格は撤回済みで、今回も比較審査の段階。固定[TASK-150-08](https://github.com/AGgameboy/astral-code/tree/c5516d48fb66f485e02deeead92813ae239b4516/art-direction/reviews/task-150-08)のZIP SHA-256 `53457752dba4bf39d7a901bdc86f7df6977a3f2071f2750946e803143c040e3b` と展開296件を照合した。 [世界設定正本](https://github.com/AGgameboy/astral-code/blob/main/art-direction/worldbuilding/WORLD_BIBLE_V1.md)

- [前後比較1](comparison-1.jpg) / [前後比較2](comparison-2.jpg) / [前後比較3](comparison-3.jpg) / [前後比較4](comparison-4.jpg)
- [見出し書体の比較](heading-options.jpg) / [個別撮影](screens/)
- [通常入口の編成見本](design-party.html) / [クエスト経由の編成見本](design-quest.html)
- [文字規格CSS](type-study.css) / [比較レイヤー](type-study.js) / [検証ログ](verification.txt) / [グリフ照合](glyphs.txt)

## 文字規格の比較候補

星界神殿の既存画面を基準に、主要見出しと、探索・編成で繰り返し読む値の差を字形・太さ・行間で表現した。候補の色は役割で使い分け、属性・レアリティ・警告の既存の意味色を保持する。

| 用途 | 候補の規格 |
| --- | --- |
| 主見出し | Noto Serif CJK JP、700、20〜26px、行高1.26、字間0.035em。通常のゴシック代替も同じ階層を保持する。色は候補の象牙系（#f0e9dc）。 |
| 本文・数値・ボタン文字 | Noto Sans CJK JPを優先。本文の行高1.45〜1.48。比較中の星石・G・Lv・HPは等幅数字を指定。ボタンとアイコンの領域は既存構造を使用。 |
| ユニット一覧 | 320・390pxは3列、768pxは5列。正方形の肖像の下に、名前13px・700を左揃え。最大2行分の初期領域を確保し、長い名前は折り返す。属性と★は左、Lvまたは未所持は右。HPは下段の可読な独立行。補助文字11px、行高1.30。 |
| 色の階層 | 名前と主見出しは候補の象牙系、属性ラベル文字は古金系、HPは抑えた明色。属性のカード縁とレアリティ印は既存の識別に使う。 |

一覧の値は既存のユニット定義、所有とLv、既存の `unitHealth()` から取得。未所持には仮のLvを表示しない。肖像を小さい幅でも正方形のまま読めるよう、名前と数値の領域を肖像から分けた。ホーム・召喚の文字調整は比較画像内の候補であり、承認済み意匠の置換を意味しない。

通常・クエストどちらの見本も画面名は **編成**。クエスト確認への戻りと、同じ編成を使うPT1〜5の設計を維持。見本のPT操作・保存・出撃は設計段階。

## 検証

- ChromiumとLinux WebKitで320・390・768pxを確認し、ホーム・編成・強化・図鑑・召喚・クエスト・ショップ・設定の前後を同じ使い捨てデータで描画。横幅、大きな所持数、文字段、設定とナビの44px操作領域、召喚ボタンへの到達、編成見本の名称と往復リンクを確認。
- Chromiumの描画フォント取得で、編成・図鑑の候補見出しにNoto Serif CJK JP、カードの名前にNoto Sans CJK JPが実際に使われたことを確認。先頭を存在しない書体名へ置き換えた状態では、見出しにもNoto Sans CJK JPを使用。代替時にも両ブラウザで同じ寸法検証を実行。
- 固定版のHTML、trial.js、roster-expansion.jsと追加表示から抽出した日本語文字・記号749種は、Fontconfigで両Noto日本語フェイスの文字集合を調べ、欠落0件。可読性は画面の表示と見切れの確認までで、被験者試験は未実施。

フォントはLinuxのシステムインストール済みNoto CJKを利用。Noto Sans CJK・Noto Serif CJKはSIL Open Font License 1.1。フォントファイルは配布物に含めていない。OS依存の候補はシステムフォントとして参照する設計で、各OS実機の導入・表示は未検証。代替順は Noto Sans CJK JP、Hiragino Sans、Yu Gothic、Meiryo、sans-serif。今回の実描画確認はNoto Sans CJK JPへの切替まで。 [Noto CJKライセンス](https://github.com/notofonts/noto-cjk/blob/main/LICENSE)

背景・ボタン配色・枠・装飾・原画は前版の資材を使用。比較CSSと表示用スクリプトは検証中のページにのみ追加し、ゲームZIPや機能、永続保存へ組み込んでいない。戦闘・勝敗には比較レイヤーを適用しない。Safari実機、実HTTPS、制作統括の独立操作、AGの意匠承認は未実施。TASK-139/148の公開停止を維持する。

## 再現

固定TASK-150-08のZIPと同梱SHA一覧を取得し照合後、`site/` に展開する。以下はPython PlaywrightとLinuxのChromium・WebKit、Noto CJKを使用し、127.0.0.1と使い捨てのブラウザ保存領域で実行する。

```bash
python -m zipfile -e astral-code-task-150-08-review.zip site
python check.py site --out /tmp/astral150-11-screens
python check.py site --webkit
```

`ASTRAL_WEBKIT_EXECUTABLE` で代替Playwright対応WebKit起動ファイルを指定できる。見本2点を直接開く場合は `trial-137/` の隔離コピーにHTML2点、`party-preview.css`、`type-study.css` を隣接配置する。正式ゲームへの配置は別承認。

次は制作統括が比較を審査し、AGが文字候補を判断する。Codexは修正指示があれば対応する。Workは待機。
