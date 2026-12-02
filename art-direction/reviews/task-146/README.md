# TASK-146 — 統合回帰・独立試遊パッケージ保全

開始HEAD `fc71657`。AG承認済みTASK-145-05から0.1.145-testを再構築。承認済みビルドの296ファイルと全バイト一致。召喚確率・天井・Pt・報酬・保存処理と画面意匠は既存の承認済み実装を使用。

- [独立試遊ZIP](astral-code-0.1.145-test.zip)
- [ZIP本体SHA-256](ZIP_SHA256.txt)／[収録296ファイルのSHA-256](SHA256SUMS.txt)
- [Chromiumの390×844px画面21枚](screens/)

固定GitのTASK-144-06転送から背景を含む32件を取得して独立SHA-256照合。APPROVAL.mdはGitHub保全版を使う既知例外。TASK-145-03承認3件、固定参照19件とノクティスは既存ビルダーが固定Gitの実バイトから照合。原画加工なし。

## 統合検証

Chromium／Linux WebKitの320・390・768px（高さ844px）で、使い捨てコンテキストを使用。ホーム、クエストと章・降臨・イベント・採取、編成、強化、図鑑、召喚、ショップとPt交換、戦闘、勝敗、ミッション、設定を確認。名前・プレイヤー枠、クエストのスクロール復元、勝敗の位置一致も確認。勝敗画面は既存の決着処理で再現した。召喚は単発、開封・詳細、続けて10連、再読込からの再開、一括開封、消費、空の交換許可リストを合成保存で確認。

## 隔離と公開停止

mainのルートWorker `7258bb87eecb9cd20eea776e254fb927738f14d8` はスコープ内のナビゲーションを処理する。同一オリジンの試遊用サブパスをルートWorkerが捕捉するケースをlocalhostで再現。別localhostオリジンではChromiumで試遊Workerのスコープ `/trial-137/`、専用キャッシュとIndexedDB、既存側のダミー保存・Worker・キャッシュの維持、試遊版のオフライン再読込を確認した。既存公開版上での書き込みや配信変更なし。実HTTPS配信先、iPhone/iPad実機、発熱、統括の独立操作再試験は未検証。TASK-139の公開停止を維持。

## 再現

```bash
python art-direction/reviews/task-145-05/build.py /tmp/astral-task138-rc.zip /tmp/astral146
python art-direction/reviews/task-146/check.py /tmp/astral146 --out /tmp/task146-screens
python art-direction/reviews/task-146/check.py /tmp/astral146 --webkit
python art-direction/reviews/task-145-04/check.py /tmp/astral146
python art-direction/reviews/task-145-04/check.py /tmp/astral146 --webkit
python art-direction/reviews/task-146/isolation.py /tmp/astral146
mkdir /tmp/task146-package
python art-direction/reviews/task-146/package.py /tmp/astral146 /tmp/task146-package
```

ZIPを展開したディレクトリを独立のlocalhostで配信し、`/trial-137/` を開く。既存公開版とは別オリジンを使用。実セーブ変更、画像生成、正式ゲーム変更、Pages設定変更、公開、mainマージは0件。
