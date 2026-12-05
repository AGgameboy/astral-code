# TASK-150-81 — 絶級基礎ステータス単独調整

凍結済みの隔離試作と再現手順を先に保存する。独立評価と回帰の再取得・公開集計は進行中で、採否は保留。初回環境の一時領域が引き継がれなかったため、固定コミットから候補・方策・seed・コードを復元し、同じ条件で生ログを回収している。

- 最終波の単独腕15件。オルバは予約なしを基準に74/78/70対照を保持。ゼフィラは炎1.25、78威力単独、既存構え費用を基準とする。凍結した候補は両ボスとも通常攻撃1,386。 [設計正本](../task-150-79/README.md) · [凍結設定](lock/lock.json)
- 固定8版の各296件と試作ZIPを照合。試作ZIPは凍結時のSHA-256と一致。差分はHTMLとSW。 [ZIP](astral-code-task-150-81-trial.zip) · [ZIP SHA-256](ZIP_SHA256.txt) · [全ファイルSHA-256](SHA256SUMS.txt) · [差分](trial.patch)
- 事前登録は開始HEADの416 CSVを走査し、過去7,630種と新規4,212種の交差ゼロを確認。ゼフィラの既存真偽値フラグによる適用条件不備は独立評価前に停止・修正し、登録表と方策を維持したまま承認済み単独腕を再検証。独立評価用ロックは `a5af3b97be4b8accb927bfc04f24a743f2f1664f`。 [事前登録](prereg/) · [調整集計](lock/calibration.csv)

## 再現

固定78 ZIPを `fixed78/` に展開し、`site/` にコピーする。成果物の `lock/` 内のPythonソースを作業ディレクトリ直下にコピーし、`python -B build81.py site` を実行。 `lock.json` は `verified-lock/`、`prereg/plan.json` は `verified-plan/` に置く。`prereg/` のCSVとSHA256SUMSを `verified-registration/` へ、調整時は `tune-*.csv`・`old-*.csv`・SHA256SUMSだけを `tuning-registration/` へ置く。 `inputs/` に開始コミットと同じ相対パスで固定版を用意する。ChromeとPlaywrightが利用できる環境で次を実行。

```sh
mkdir -p data logs screens
python -B runner81.py tune 0 1
python -B runner81.py replay 0 1
python -B runner81.py evaluate 0 1
python -B runner81.py replace 0 1
python -B runner81.py regress 0 1
python -B aggregate81.py final
```

各独立方策400戦で120勝以下が数値条件。Wilsonは参考。期限偏重、攻略可能性とイグニス依存は別審査。固定版・実セーブ・本番・配信・課金・mainへの変更なし。正式採用はAGの別承認。
