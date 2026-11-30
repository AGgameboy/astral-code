# TASK-059 配備候補と復帰

候補URLは https://aggameboy.github.io/astral-code/playtest-058/ 。未配備。AGの個別承認前にmainやPagesを更新しない。既存の本番0.1.20と057Sの復帰基準はそれぞれ18589bf、91cf140。

## パッケージ

実行ファイル12点と配信用画像272点、計284点。原画・監査・参考資料・Git履歴・テスト・ログを含めない。基準のコミットは deploy-manifest.json の source に記載。配備候補のアーカイブは playtest-058 ディレクトリのみを含む。SHA-256は 40661ded794ab09eeb03886b16fdbfb69be5a47042e50214ed10834974671d95 。

再現はリポジトリから `python tools/package_playtest_059.py /tmp/059-site/playtest-058 --manifest /tmp/playtest-058-manifest.json`。同じハッシュのtar.gzには、ディレクトリを `tar --sort=name --mtime=@0 --owner=0 --group=0 --numeric-owner -C /tmp/059-site -cf - playtest-058 | gzip -n` で固める。既存フォルダーの上書きを防ぐため、出力先の playtest-058 は存在しないパスを使用する。

承認後の変更範囲は新規 playtest-058 ディレクトリのみ。公開前後で本番と057Sの入口・配信版を照合し、新試遊の入口、主要素材、Workerのスコープ、初回と復帰を確認する。

## 保存分離と引継ぎ

- 本番と同じオリジンでも、Workerのスコープは /astral-code/playtest-058/ に限定。IndexedDB、localStorageの保存・設定、ロック、Cache Storageは058専用。バージョン切替時の削除候補も058キャッシュのみ。
- 新試遊を最初にオンラインで開く。選択中のプレイヤーに057Sのデータがあり、058の保存枠が空なら、ホームの設定から「057Sからコピー」を一度選ぶ。057SのIndexedDBを読み取り専用で参照し、未保存の場合は旧試遊のlocalStorageを参照する。両プレイヤーは別枠。所持、編成、星石、天井、進行、未開封召喚を含むスナップショットを新枠へ保存する。
- 同じ枠の再コピーは禁止。新枠のロックとIndexedDBのリビジョン照合により、別タブから重複書込みを防ぐ。編集した双方のセーブをマージする機能はない。異なるサイト・端末にある旧セーブや、057Sの開発者テスト枠は対象外。
- 元へ戻る場合は[057S](https://aggameboy.github.io/astral-code/playtest-057s/) または[本番](https://aggameboy.github.io/astral-code/)をオンラインで開く。サイトデータの削除は不要。配備を取り消す場合は新規試遊ディレクトリの追加コミットだけをrevertする。オフラインで残る新試遊は接続復帰時にあらためて配備停止を確認。

ループバックで本番・057S・058を同一オリジンに置き、同時コピー、既存データ保全、更新中断・再試行、オフライン表示、旧URL復帰を試験。Chromiumはネットワークオフラインも使用。WebKitはサーバー失敗時のWorkerフォールバックを確認し、実機の機内モードは未検証。公開承認待ち。
