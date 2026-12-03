# TASK-150-18 — 5編成共有・保存と出撃導線の隔離実装

開始HEAD `4bfc691f57be708ae747bbde0b7a8a4b97683da5`。固定[TASK-150-16](https://github.com/AGgameboy/astral-code/tree/ffe132ebeb701d505a7da370418bf071d79845b8/art-direction/reviews/task-150-16)の隔離試遊ZIP（SHA-256 `eabacb9853ec1dfc48f2ebd8481f6507fb0a6fb26f40931a27888c61b3d12e5a`）を再利用。原本ZIPと296件のSHA-256を照合し、重複・危険な展開パス・シンボリックリンクがないことを確認した。差分は `index.html`、`trial.js`、`ui.css` の3件。残る293件は原本と一致。

- [隔離試遊ZIP](astral-code-task-150-18-trial.zip) / [ZIPのSHA-256](ZIP_SHA256.txt) / [収録296件のSHA-256](SHA256SUMS.txt)
- [差分](trial.patch) / [390×844の撮影](screens/) / [検証ログ](verification.txt)

## 編成・保存・出撃

- ホームの「編成」と、クエストの選択済みステージから入る「編成」は同じ画面と保存を使う。PT1〜5は各5枠。クエスト経由では選択済みクエストに戻り、使用PTを確認してから「出撃」を押す。勝敗後の再挑戦と次ステージは従来の導線を使用する。
- 旧形式の `party` は読込時にPT1へ移行。短い旧配列は空枠を補う。PT2〜5は初期状態で空、PT1を選択。読込だけでは元データを書き換えず、最初に成功した保存で移行結果を記録する。
- `parties`、`selectedParty`、既存処理が参照する選択中の `party` を同じIndexedDBレコード、同じリビジョンで保存する。切替・枠編集・順序変更を自動保存する。別PT間で同一ユニットを使える。単一PTの重複と未所持ユニットは保存検証で拒否。保存済み選択PTと戦闘が参照する編成を一致させる。
- リーダーが空のPTは確認画面で出撃を無効にし、出撃処理側でも拒否する。消費や未決着レシート作成の前に判定する。不正な旧形式と新形式は既存のセーブ復旧表示へ遷移し、元レコードを保持。書込競合は既存の排他・リビジョン検証を使用する。

## 検証結果

- Chromium／Linux WebKitで320・390・768pxの合成保存を使用。320pxの編成試験は高さ620px。PT切替、5枠、別PTでの同一ユニット、同一PTの重複防止、並べ替え、5列正方形、44px、最後の選択と内容の再読込を確認。
- 旧localStorageと旧IndexedDBの両方で移行前の元バイトを保持し、次回保存でPT1を引き継いだ。不正な旧編成と新形式の別PT重複を使った破損試験で書込拒否・元バイト保持。別タブの先行更新を古いタブが上書きしないことも確認。
- ストーリー・降臨・イベント・採取で編成から選択済みクエストへ戻れることを確認。空PTはスタミナも未決着レシートも変更しない。STAGE 2でPT2のメンバー、リーダースキル、HPを戦闘で照合した。
- 通常画面と戦闘・勝敗・召喚の回帰は両ブラウザの3幅で合格。Chromiumの別localhostオリジンでWorker・IndexedDB・キャッシュの隔離とオフライン再読込を確認した。

実機Safari、実HTTPS、制作統括の独立操作は未実施。正式ゲーム・実セーブ・原画に変更なし。TASK-139/148公開停止を維持し、正式反映・公開・mainマージは行っていない。次は制作統括が隔離版を独立審査し、AGが後続工程を判断する。CodexとWorkは次の指示まで待機。

## 再現

固定TASK-150-16のZIPと収録SHA一覧を取得し、一覧を `before-SHA256SUMS.txt` として保存する。Python Playwright、Chromium、Linux WebKitとGitを使用する。

```bash
python build.py astral-code-task-150-16-trial.zip before-SHA256SUMS.txt isolated
python check-parties.py isolated/site --out /tmp/task150-18-screens
python check-parties.py isolated/site --webkit
python check-flows.py isolated/site
python check-flows.py isolated/site --webkit
python check-summon.py isolated/site
python check-summon.py isolated/site --webkit
python check-isolation.py isolated/site
```

WebKit起動ファイルの指定は `ASTRAL_WEBKIT_EXECUTABLE`。手動試遊ではZIPの展開ルートを既存版とは別の127.0.0.1ポートで配信し、`/trial-137/` を開く。使い捨てのブラウザ保存を使用する。基準版に同じ保存先で戻す試験は対象外。
