# TASK-150-04 — 固定試遊版ベースの共通UI審査専用ビルド

開始HEAD `d67ee1588a6ed821f945cc91313b990a47a8333d`。固定コミット `2f1968ff04b57730f6f613ecd77d54ad2e2dc521` の[TASK-146原本](https://github.com/AGgameboy/astral-code/tree/2f1968ff04b57730f6f613ecd77d54ad2e2dc521/art-direction/reviews/task-146)を直接取得。ZIP SHA-256 `a5083073b984ba60abe68adfd5beacfb1c2b5dc0a9f57f1efaf4b20ea4fdf350` と収録296件が一致。重複・欠落・余分・展開パス逸脱・symlinkなし。原本から別ディレクトリに展開して作業した。

## 審査成果物

- [審査専用ZIP](astral-code-task-150-04-review.zip) / [ZIPのSHA-256](ZIP_SHA256.txt) / [296件のSHA-256](SHA256SUMS.txt)
- [変更差分](review.patch) / [ビルド手順の実装](build.py) / [PT5組とクエスト直前編成の設計見本](PARTY_DESIGN.md)
- [390×844px 個別撮影34枚](screens/) / [固定版との比較 1](comparison-1.jpg) / [比較 2](comparison-2.jpg) / [比較 3](comparison-3.jpg) / [追加13状態](additional-states.jpg)

審査側の変更は `trial-137/index.html` と `trial-137/ui.css` の2件。残る294件は原本と同じSHA-256。原画・背景・セーブストア・Service Worker・戦闘本体・召喚/報酬処理は原本を使用する。

## 共通化した表示と導線

- 通常画面の一体型2段ヘッダーは上段に名前・星石・G・設定、下段にRANK/EXPとスタミナ。長い名前は省略表示し、設定で全文を確認できる。名前・数値・ゲージは既存の保存データから表示する。
- 下部にホーム・強化・召喚・図鑑・ショップの単一ナビを使用し、通常画面の上部ホームを撤去。排出一覧・召喚結果は召喚、Pt交換はショップを選択表示。既存の画面内の戻る操作を維持。戦闘・勝敗リザルトでは専用レイアウトを使い、ナビは非表示。
- 既存のフレームとアイコンを再利用し、一般の見出し・ボタンの最小高さ・スクロール一覧・ダイアログの表示ルールを共通CSSにまとめた。ホームの承認背景・立ち絵・個別配置処理、召喚の承認背景・ノクティス・装飾を再利用。共通ナビに必要な高さのため召喚の立ち絵表示高を調整。短い画面では召喚領域を縦スクロールできる。
- 設定の入口は通常画面で共通。保存枠切替・資金補充などの開発者操作は既存のホーム限定条件に合わせてホームの設定に表示する。PT5組とクエスト直前編成は設計のみ。今の操作画面は固定版の単一編成を使用する。

## 確認結果

- ChromiumとLinux WebKitで320・390・768pxを確認。共通ヘッダーと下部ナビが通常画面間で同じ座標、設定・ナビの各ボタンが44×44px以上。390px幅で共通ヘッダーはChromium 91px・Linux WebKit 90px。長い名前・10桁の星石とG、横溢れ、一覧の正方形、設定・戦闘・勝敗の表示条件を確認。安全領域にはCSS env(safe-area-inset-*)を使用。召喚導線は320×568pxを含み、必要時にスクロールして全ボタンへ到達した。
- 召喚0.1%／12%／35%／52.9%、100回目で★6・天井リセット、重複10Pt・交換150Pt・許可リスト空、単発／10連の消費と開封、再読込後の再開を確認。合成の保存枠切替、進化素材の条件、勝利の報酬受領記録と敗北時の素材・受領記録維持も確認。
- 127.0.0.1の別ポートのChromiumで試遊Workerの /trial-137/ スコープ、専用IndexedDB・キャッシュ、模擬既存側のストレージ保全、オフライン再読込を確認。同一オリジンの模擬ルートWorkerによる捕捉も確認した。

撮影の01〜21はTASK-146の21状態に対応し、比較用の固定版JPEGはGit blobを照合して再利用した。追加撮影は長い名前・10桁残高、図鑑詳細、強化、属性選択、召喚入口・排出一覧・単発の未開封/開封/詳細・10連の未開封/開封、進化可能/完了。既存の使い捨て保存に必要な条件を用意してゲームの操作で表示した。勝敗は既存の決着処理で再現しており、実際の戦闘操作で勝敗を両方出した試験とは区別する。

未撮影は戦闘中の設定・降臨の波間・戦闘離脱時のブラウザ確認、素材不足やセーブ破損などの異常状態、許可リストが空のため成立しないPt交換確認、PT5組とクエスト直前編成。Linuxブラウザのエミュレーションで確認したため、物理ノッチの実測・Safari実機・発熱・実HTTPSは未検証。制作統括の独立審査とAGの完成意匠承認は未実施。

## 再現

固定コミットの `astral-code-0.1.145-test.zip` と `SHA256SUMS.txt` を取得し、後者を `original-SHA256SUMS.txt` として参照する。このディレクトリから次を実行する。ビルド先は新規ディレクトリを指定する。

```bash
python build.py astral-code-0.1.145-test.zip original-SHA256SUMS.txt /tmp/astral150-review
python check.py /tmp/astral150-review/site --out /tmp/astral150-screens
python check-summon.py /tmp/astral150-review/site --out /tmp/astral150-screens
python check.py /tmp/astral150-review/site --webkit
python check-summon.py /tmp/astral150-review/site --webkit
python check-isolation.py /tmp/astral150-review/site
```

Python Playwright、Chromium（スクリプト既定は `/usr/bin/chromium`）、Linux WebKitとその実行依存が必要。代替のPlaywright対応WebKit起動ファイルは `ASTRAL_WEBKIT_EXECUTABLE` で指定できる。手操作では審査ZIPを展開し、使い捨てブラウザで既存版と別の127.0.0.1ポートの `/trial-137/` を開く。既存オリジンで審査版を起動しない。

TASK-139/148の公開停止を維持。制作統括が審査用ZIPの再照合と独立審査を行い、AGが一括で意匠を判断する。正式反映・配信は個別承認。CodexとWorkは次の登録指示まで待機。
