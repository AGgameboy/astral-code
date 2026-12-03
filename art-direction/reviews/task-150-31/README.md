# TASK-150-31 — 期間限定ミッション受領台帳の隔離試作

開始コミット `9b3f05e1ceba8dfb68dfd4dc71df9c43eaa27973`。TASK-150-26の計画と固定TASK-150-18のREADMEを参照した。固定ZIPのSHA-256 `00765baecb455d323444c9c9f8ff4d5802bd0c021f3bc99b717f3a44d9351001` と全296件を照合し、別の127.0.0.1オリジンで複製を検証した。試作ZIPも296件。差分は `index.html`、`trial.js`、`sw.js` の3件で、293件は同一。固定ZIPと素材の変更は0件。 [固定版](../task-150-18/README.md)

[試遊ZIP](astral-code-task-150-31-trial.zip) · [ZIP SHA-256](ZIP_SHA256.txt) · [収録296件のSHA-256](SHA256SUMS.txt) · [差分](trial.patch) · [撮影](screens/) · [検証ログ](verification.txt)

## 試作仕様

- 対象は既存イベント STAGE 7の勝利。開催Aは2030-01-01 00:00 UTCから翌日同時刻まで、開催Bは2030-01-03 00:00 UTCから翌日同時刻まで。開始時刻を含み終了時刻を含まない。両開催の報酬は仮の星石17。日時と報酬の正式値は別承認。
- 出撃と勝利確定が同一開催内にある場合だけ、開催ID＋課題IDで受領可能になる。開催中に既存のミッション画面から受領できる。既存イベントの初回報酬フラグはそのまま保持し、別開催の再受領で初回報酬を再付与しない。
- 台帳を既存の `trial137` に保持する。旧形式で台帳が欠ける場合は空として扱う。勝利と進捗、受領と星石残高はそれぞれ同じIndexedDBレコードにまとめて確定し、既存Web Locksとリビジョン比較を再利用する。失敗時に残高・台帳をメモリや互換ミラーへ反映しない。
- 既存の共通UIや戦闘・召喚ロジック、画像、CSSは共用。既存のミッション画面に試作欄を追加し、試作JSのURLとService Workerキャッシュ名を分けた。

## 再現

Python Playwright、Chromium、Linux WebKitを使用。Linux WebKitの実行ファイルは、必要に応じて `ASTRAL_WEBKIT_EXECUTABLE` で指定する。ZIPは試験用の空の `site/` に展開する。テストは使い捨ての保存と固定時計を使い、ローカルの空きポートにのみバインドする。

```bash
sha256sum -c ZIP_SHA256.txt
unzip astral-code-task-150-31-trial.zip -d site
(cd site && sha256sum -c ../SHA256SUMS.txt)
python check-missions.py site --out local-screens
python check-missions.py site --webkit
python ../task-150-18/check-parties.py "$(realpath site)"
python ../task-150-18/check-flows.py "$(realpath site)"
python ../task-150-18/check-summon.py "$(realpath site)"
```

回帰の3コマンドに `--webkit` を付けてLinux WebKitでも実行する。手動確認は新規の使い捨てブラウザプロファイルを使用し、既存試遊版と異なる127.0.0.1ポートの `/trial-137/` を開く。試作の撮影は検証スクリプトで固定時計を設定して取得した。検証で勝利判定を渡す箇所は、出撃後に本番と同じ勝利保存経路を呼ぶテスト用操作。実機Safari・実HTTPS・制作統括の独立操作は未検証。公開・本番・実セーブ・main・課金の変更は行っていない。
