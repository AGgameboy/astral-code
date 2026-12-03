# TASK-150-35 — イベント復刻・受領猶予の隔離試作

開始HEAD `f0370d7ee7db18e870620ade89d2f48f70bc408e`。固定150-31の取得元は `8cc0d9846d8f7ff78c36a02f77b70468b0c46eea`、ZIPのSHA-256は `dc449cbce71b108aeff2fdc3b8b509a1ee44f4fa5f436d270294f3214a30d8ca`。固定ZIP本体と296件を照合し、別localhostオリジンで複製を使用した。試作ZIPの差分は `index.html`、`trial.js`、`sw.js` の3件。残る293件は基準と一致する。 [固定150-31](../task-150-31/README.md) · [TASK-150-33設計](../../../WORK_REPORT.md#task-150-33--復刻スケジュールイベント入口の設計)

[隔離ZIP](astral-code-task-150-35-trial.zip) · [ZIP SHA-256](ZIP_SHA256.txt) · [全296件SHA-256](SHA256SUMS.txt) · [差分](trial.patch) · [撮影](screens/) · [検証ログ](verification.txt)

## 試験仕様

| 開催 | 開始 UTC | 終了 UTC | 受領期限 UTC | 試験報酬 |
| --- | --- | --- | --- | --- |
| A `prototype-a` | 2030-01-01 00:00 | 2030-01-02 00:00 | 2030-01-02 12:00 | 星石17 |
| 復刻 B `prototype-b` | 2030-01-03 00:00 | 2030-01-04 00:00 | 2030-01-04 12:00 | 星石17 |

- 恒久イベントは `event-7`（霧港の灯火・既存STAGE 7）、達成判定は出撃と勝利確定の両方が同じ開催の `開始 ≤ 時刻 < 終了` に入る場合。課題IDと開催IDの組で受領履歴を保持する。開催IDは復刻ごとに新規に割り当てる。固定150-31で発行済みのA・BのIDを引き継ぐため、旧試作の受領履歴を再付与しない。
- 開催中と終了後12時間は達成済みだけ受領できる。期限到達時点で未受領分は失効し、履歴には「受領期限切れ」と表示する。自動配布・繰越は行わない。受領処理は押下時の開催IDを再評価し、異なる開催に振り替えない。同一IndexedDBトランザクションで星石を加算し台帳を更新する。既存ステージ初回報酬の処理は従来どおり。
- 既存のクエスト → イベントと対象グループに試作案内を表示し、既存ミッション欄へ案内する。開催予定・開催中・開催終了・期限切れ・復刻を表示する。UTCで判定し、端末の現地時刻とUTCオフセットを表示する。現地時刻を取得できない場合はUTC表記。フォーカス復帰・表示復帰と画面表示中に案内を更新する。
- 期間課題はループバックホストでのみ有効。実行中の壁時計と単調時計のずれが5秒を超えた場合や保存済み時計より過去になった場合は、そのページの期間課題を保留する。時刻を取得できない場合も期間課題の進捗・受領を保留する。通常イベントは利用可能。大きなずれはスリープ復帰時にも起こり得るため、試験では時計の状態を確認してページを再読み込みする。最初の観測前の時計変更や再読み込みをまたいだ前倒し、小さなずれ、保存改変を検知できない場合がある。正式な信頼時刻・進捗・受領検証は別設計・別承認。

## 再現

Python Playwright、Chromium、Linux WebKitを使用する。必要に応じて `ASTRAL_WEBKIT_EXECUTABLE` でWebKit実行ファイルを指定する。各スクリプトは別の127.0.0.1空きポートと使い捨てのブラウザ保存を使う。

```bash
sha256sum -c ZIP_SHA256.txt
unzip astral-code-task-150-35-trial.zip -d site
(cd site && sha256sum -c ../SHA256SUMS.txt)
python check-schedule.py site --out local-screens
python check-schedule.py site --webkit
python ../task-150-18/check-parties.py "$(realpath site)"
python ../task-150-18/check-flows.py "$(realpath site)"
python ../task-150-18/check-summon.py "$(realpath site)"
```

末尾3コマンドには `--webkit` を付けてLinux WebKitでも実行する。撮影はChromiumの390px。合成セーブと固定時計を使用し、勝利は出撃後に既存の勝利確定処理をテストから呼ぶ。実機Safari、実HTTPS、制作統括の独立操作は未検証。日時・報酬は隔離試験値。
