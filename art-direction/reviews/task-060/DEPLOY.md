# TASK-060 省電力候補の配備・復帰

候補版は 0.1.60-test。配備候補URLは https://aggameboy.github.io/astral-code/playtest-060/ 。外部配備はAGの個別承認待ち。既存本番、公開057S、TASK-059の058候補はそれぞれ保持する。

## 配備物

許可リストはTASK-059と同じ実行ファイル12点と配信用画像272点。画像はすべて058と同じバイト列。原画、参考画像、監査資料、テストソースは含めない。[個別SHA-256と実装コミット](deploy-manifest.json)

```sh
python tools/package_playtest_060.py /tmp/preview/playtest-060 <runtime_source> --manifest /tmp/playtest-060-manifest.json
tar --sort=name --mtime=@0 --owner=0 --group=0 --numeric-owner -C /tmp/preview -cf - playtest-060 | gzip -n
```

アーカイブSHA-256は `151721c6b2282e5003aa801f70f3df6960406a049dfb3182b9ede74d11bf9342`。既存パッケージの上書きを避けるため出力先のフォルダーが存在しない場所で実行する。

## セーブと復帰

060専用の保存キー、IndexedDB、ロック、Cache Storage、音量と演出設定、Workerスコープを使用。058候補と同じ057S読取専用コピー画面を備え、選択中プレイヤーの空き枠にのみデータをコピーする。058の保存データは058側に残る。

初回はオンラインで開く。元へ戻るときは利用していた旧URLを開く。セーブやサイトデータの削除は不要。配備後に公開を取り消す場合は候補ディレクトリの追加だけを取り消す。外部公開後はHTTP、バージョン、許可リスト、Workerスコープ、セーブコピー、旧版起動を再照合する。

- [公開済み057S](https://aggameboy.github.io/astral-code/playtest-057s/)
- [本番0.1.20](https://aggameboy.github.io/astral-code/)
- [保持した058候補の配備手順](../task-059/DEPLOY.md)
